package com.atf.reporting.bridge;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.*;

/** Versioned local transport only; the pinned publication owns rendering and artifact inspection. */
public final class Bridge {
    public enum Outcome { PASS, FAIL, SKIP }
    public enum Engine { playwright, selenium; public String id() { return name(); } }
    public record RunConfiguration(Path projectRoot, Engine engine, boolean headless, Duration timeout, int width, int height, java.net.URI baseUrl, Path reportDirectory) { }
    public record Comparison(String name, String expected, String actual, boolean passed) { }
    public record BrowserExchange(List<Comparison> comparisons, String method, java.net.URI url, int status,
                                  String requestJson, String responseJson, String contentType, long elapsedNanos, long sequence) {
        public BrowserExchange {
            comparisons = List.copyOf(comparisons);
            if (comparisons.isEmpty() || status < 100 || status > 599 || elapsedNanos < 0 || sequence < 0
                    || url.getHost() == null || url.getUserInfo() != null
                    || !Set.of("http", "https").contains(url.getScheme())) {
                throw new IllegalArgumentException("Invalid browser exchange evidence");
            }
        }

        public boolean passed() { return comparisons.stream().allMatch(Comparison::passed); }
    }

    public record UiAuditEvent(Kind kind, String title, String target, List<Comparison> comparisons, byte[] screenshot,
                               long elapsedNanos, Throwable failure, List<BrowserExchange> exchanges) {
        public enum Kind { ACTION, VALIDATION, FAILURE }
        public UiAuditEvent {
            comparisons = List.copyOf(comparisons);
            exchanges = List.copyOf(exchanges);
            screenshot = screenshot.clone();
            if (elapsedNanos < 0 || kind == Kind.ACTION && !comparisons.isEmpty() || kind == Kind.VALIDATION && comparisons.isEmpty()) throw new IllegalArgumentException("Invalid audit ownership or elapsed time");
            if (kind == Kind.ACTION && failure != null || kind == Kind.FAILURE && (failure == null || comparisons.stream().anyMatch(Comparison::passed))
                    || kind != Kind.VALIDATION && !exchanges.isEmpty()) throw new IllegalArgumentException("Audit kind and failure evidence are contradictory");
        }
    }
    public interface UiAuditSink {
        void accept(UiAuditEvent event);
        default byte[] capture(java.util.function.Supplier<byte[]> observation) { return observation.get(); }
    }
    public static final class Closeables {
        public static void closeAll(AutoCloseable... resources) {
            Throwable primary = null;
            for (AutoCloseable resource : resources) try { if (resource != null) resource.close(); } catch (Throwable next) { if (primary == null) primary = next; else if (primary != next) primary.addSuppressed(next); }
            if (primary instanceof Error error) throw error;
            if (primary instanceof RuntimeException error) throw error;
            if (primary != null) throw new IllegalStateException(primary);
        }
    }
    private final ObjectMapper json = new ObjectMapper();
    private ReportRun run;
    private ReportCase active;
    private boolean ready, preparing, cleanup, terminal, closed, flushed;
    private long previous;
    private static String required(JsonNode node, String key) {
        JsonNode value = node.get(key);
        if (value == null || !value.isTextual() || value.asText().isBlank()) throw new IllegalArgumentException("Missing text field: " + key);
        return value.asText();
    }
    private static void fields(JsonNode node, String... names) {
        Set<String> allowed = new HashSet<>(List.of(names));
        node.fieldNames().forEachRemaining(key -> { if (!allowed.contains(key)) throw new IllegalArgumentException("Unknown protocol field: " + key); });
    }
    private Object dispatch(JsonNode request) throws Exception {
        if (!request.isObject() || !request.path("version").isIntegralNumber() || request.path("version").asInt(-1) != 1 || !request.path("id").isIntegralNumber() || request.path("id").asLong() <= previous) throw new IllegalArgumentException("Protocol version 1 and an increasing request id are required");
        previous = request.path("id").asLong();
        String op = required(request, "op");
        fields(request, "version", "id", "op", "payload");
        JsonNode data = request.path("payload");
        if (closed) throw new IllegalStateException("The report session is closed");
        if (flushed && !Set.of("hello", "audit", "close").contains(op)) throw new IllegalStateException("The report inventory is already closed");
        switch (op) {
        case "hello": {
            fields(data);
            Path origin = Path.of(atf.reporting.ui.UiExtentReportSession.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            return Map.of("protocol", 1, "coordinate", "atf.api:atf-reporting:1.0.0-j31", "jarSha256", HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(origin))));
        }
        case "open": {
            if (run != null) throw new IllegalStateException("A report is already open");
            fields(data, "root", "engine", "headless", "timeoutNanos", "width", "height", "baseUrl", "directory", "suite");
            int width = data.path("width").asInt(), height = data.path("height").asInt();
            long nanos = data.path("timeoutNanos").asLong();
            var uri = java.net.URI.create(required(data, "baseUrl"));
            if (width < 320 || width > 3840 || height < 200 || height > 2160 || nanos < 1 || nanos > 300_000_000_000L || !data.path("headless").isBoolean() || !("https".equals(uri.getScheme()) || "http".equals(uri.getScheme())) || uri.getHost() == null || uri.getUserInfo() != null) throw new IllegalArgumentException("Invalid report configuration");
            var configuration = new RunConfiguration(Path.of(required(data,"root")), Engine.valueOf(required(data,"engine")), data.path("headless").asBoolean(), Duration.ofNanos(nanos), width, height, uri, Path.of(required(data,"directory")));
            if (!configuration.projectRoot().isAbsolute() || !configuration.reportDirectory().isAbsolute()) throw new IllegalArgumentException("Report paths must be absolute captured paths");
            run = new ReportRun(configuration, required(data,"suite"));
            return Map.of("path", run.path().toString());
        }
        case "case":
            fields(data, "testClass", "testPackage", "title", "method");
            if (run == null || active != null) throw new IllegalStateException("Open a run and finish its previous case first");
            active = run.openCase(required(data,"testClass"), required(data,"testPackage"), required(data,"title"), data.path("method").asText(""));
            ready = false; preparing = false; cleanup = false; terminal = false; return Map.of();
        case "ready":
            fields(data, "browser"); requireCase(); if (ready || preparing || cleanup) throw new IllegalStateException("Browser readiness is only valid during setup"); active.ready(required(data,"browser")); ready = true; return Map.of();
        case "begin-preparation":
            fields(data, "browser"); requireCase(); if (ready || preparing || cleanup) throw new IllegalStateException("Preparation requires a newly acquired browser");
            active.beginPreparation(required(data, "browser")); preparing = true; return Map.of();
        case "complete-preparation":
            fields(data); requireCase(); if (!preparing || cleanup) throw new IllegalStateException("No active browser preparation to complete");
            active.completePreparation(); preparing = false; ready = true; return Map.of();
        case "event": {
            fields(data, "kind", "title", "target", "comparisons", "screenshot", "elapsedNanos", "failure", "exchanges");
            requireCase(); if ((!ready && !preparing) || cleanup) throw new IllegalStateException("Observations require setup or an active test body");
            if (!data.path("elapsedNanos").isIntegralNumber()) throw new IllegalArgumentException("Elapsed time is required");
            active.accept(new UiAuditEvent(UiAuditEvent.Kind.valueOf(required(data,"kind")), required(data,"title"), required(data,"target"),
                    comparisons(data.path("comparisons")), Base64.getDecoder().decode(data.path("screenshot").asText()),
                    data.path("elapsedNanos").asLong(), cause(data), exchanges(data.path("exchanges"))));
            return Map.of();
        }
        case "failure":
            fields(data, "title", "failure", "screenshot"); requireCase(); active.failure(required(data,"title"), Objects.requireNonNull(cause(data), "Failure diagnostic is required"), Base64.getDecoder().decode(data.path("screenshot").asText())); return Map.of();
        case "skip":
            fields(data, "reason"); requireCase(); active.skipped(required(data,"reason")); return Map.of();
        case "cleanup":
            fields(data, "outcome"); requireCase(); if (cleanup) throw new IllegalStateException("Cleanup has already started"); active.beginCleanup(Outcome.valueOf(required(data,"outcome"))); cleanup = true; return Map.of();
        case "released":
            fields(data, "browser"); requireCase(); if (!cleanup) throw new IllegalStateException("Browser release evidence requires active cleanup");
            active.released(required(data, "browser")); return Map.of();
        case "finish": {
            fields(data, "outcome"); requireCase(); if (!cleanup) throw new IllegalStateException("Cleanup must precede a terminal verdict");
            Outcome outcome = active.finish(Outcome.valueOf(required(data,"outcome"))); terminal = true; active = null; return Map.of("outcome", outcome.name());
        }
        case "flush":
            fields(data);
            if (run == null || active != null) throw new IllegalStateException("Finish every invocation before publishing the report");
            run.close(); flushed = true; return Map.of("path", run.path().toString(), "inspected", true);
        case "audit":
            fields(data, "path");
            if (!flushed) throw new IllegalStateException("Publish and close the source-authored inventory before auditing a candidate");
            Path candidate = Path.of(required(data, "path")).toAbsolutePath().normalize();
            if (!candidate.getParent().equals(run.path().toAbsolutePath().normalize().getParent())) throw new IllegalArgumentException("Candidate must belong to the report directory");
            run.inspectCandidate(candidate);
            var document = org.jsoup.Jsoup.parse(Files.readString(candidate));
            var comparisons = document.select("#test-view table.helm-validation-table tbody > tr").stream()
                    .map(row -> row.select("td").stream().map(org.jsoup.nodes.Element::text).toList()).toList();
            var actions = document.select("#test-view details.atf-ui-action-sequence").stream()
                    .map(owner -> Map.of("collapsed", !owner.hasAttr("open"), "rows", owner.select("table.atf-ui-action-table tbody > tr").stream().map(org.jsoup.nodes.Element::text).toList())).toList();
            return Map.of("inspected", true, "comparisons", comparisons, "actions", actions);
        case "close":
            fields(data);
            if (run == null || active != null) throw new IllegalStateException("Finish every invocation before closing the report"); run.close(); closed = true; return Map.of("path", run.path().toString(), "inspected", true);
        default: throw new IllegalArgumentException("Unknown protocol operation: " + op);
        }
    }

    private static List<Comparison> comparisons(JsonNode rows) {
        if (!rows.isArray()) throw new IllegalArgumentException("Comparisons must be an array");
        var parsed = new ArrayList<Comparison>();
        for (JsonNode row : rows) {
            fields(row, "name", "expected", "actual", "passed");
            if (!row.path("passed").isBoolean() || !row.path("expected").isTextual() || !row.path("actual").isTextual())
                throw new IllegalArgumentException("Comparison values and boolean verdict are required");
            parsed.add(new Comparison(required(row, "name"), row.path("expected").asText(), row.path("actual").asText(), row.path("passed").asBoolean()));
        }
        return parsed;
    }

    private static List<BrowserExchange> exchanges(JsonNode rows) {
        if (rows.isMissingNode()) return List.of();
        if (!rows.isArray()) throw new IllegalArgumentException("Browser exchanges must be an array");
        var parsed = new ArrayList<BrowserExchange>();
        for (JsonNode row : rows) {
            fields(row, "comparisons", "method", "url", "status", "requestJson", "responseJson", "contentType", "elapsedNanos", "sequence");
            if (!row.path("status").isIntegralNumber() || !row.path("elapsedNanos").isIntegralNumber()
                    || !row.path("sequence").isIntegralNumber() || !row.path("requestJson").isTextual()
                    || !row.path("responseJson").isTextual() || !row.path("contentType").isTextual())
                throw new IllegalArgumentException("Browser exchange lacks original request, response or numeric evidence");
            parsed.add(new BrowserExchange(comparisons(row.path("comparisons")), required(row, "method"),
                    java.net.URI.create(required(row, "url")), row.path("status").asInt(), row.path("requestJson").asText(),
                    row.path("responseJson").asText(), row.path("contentType").asText(), row.path("elapsedNanos").asLong(), row.path("sequence").asLong()));
        }
        return parsed;
    }
    private static Throwable cause(JsonNode data) { return data.path("failure").isTextual() && !data.path("failure").asText().isBlank() ? new IllegalStateException(data.path("failure").asText()) : null; }
    private void requireCase() { if (active == null || terminal) throw new IllegalStateException("No active report case"); }
    public static void main(String[] args) throws Exception {
        var protocol = new PrintWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8), true);
        System.setOut(System.err);
        var bridge = new Bridge(); boolean abandoned = false;
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null;) {
                long id = -1;
                try {
                    if (line.length() > 16 * 1024 * 1024) throw new IllegalArgumentException("Protocol frame exceeds 16 MiB");
                    JsonNode request = bridge.json.readTree(line); id = request.path("id").asLong(-1);
                    Object result = bridge.dispatch(request);
                    protocol.println(bridge.json.writeValueAsString(Map.of("version",1,"id",id,"ok",true,"result",result)));
                    if (bridge.closed) break;
                } catch (Exception failure) {
                    failure.printStackTrace(System.err);
                    protocol.println(bridge.json.writeValueAsString(Map.of("version",1,"id",id,"ok",false,"error",failure.getClass().getSimpleName() + ": " + Objects.toString(failure.getMessage(), "Bridge operation failed"))));
                }
            }
        } finally {
            if (!bridge.closed && bridge.run != null) { abandoned = true; bridge.run.close(); }
        }
        if (abandoned) System.exit(2);
    }
}
