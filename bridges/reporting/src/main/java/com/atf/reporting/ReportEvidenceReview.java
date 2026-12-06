package com.atf.reporting;

import com.fasterxml.jackson.databind.JsonNode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.jsoup.nodes.Element;

/** Checks original Tests-view values and checkpoint ownership, including nested browser API evidence. */
public final class ReportEvidenceReview {
    private ReportEvidenceReview() { }

    public static List<String> publishedContract(Path html) {
        var inspection = atf.reporting.artifact.ReportArtifactInspector.inspect(html);
        return inspection.isCompliant() ? List.of() : inspection.violations();
    }

    public static List<String> inspect(Path html, JsonNode audit) throws Exception {
        var view = org.jsoup.Jsoup.parse(Files.readString(html)).selectFirst("#test-view");
        if (view == null) return List.of("REPORT-OWNER: Repair hint: restore the original Tests view.");
        var findings = new ArrayList<String>();
        var rendered = new java.util.HashMap<String,java.util.ArrayDeque<Element>>();
        int ownedGroups = 0, ownedImages = 0;
        // The original artifact stores each class here; the browser clones its test-contents into test-content-detail.
        for (var item : view.select(".test-list > .test-list-wrapper > .test-list-item > .test-item")) {
            var name = item.selectFirst("> .test-detail > .name");
            var contents = item.selectFirst("> .test-contents");
            var heading = contents == null ? null : contents.selectFirst("> .detail-head .info > h5");
            if (name == null || heading == null || name.text().isBlank() || !name.text().equals(heading.text())) {
                findings.add("REPORT-CASE: Repair hint: preserve the matching rendered class list and detail heading.");
                continue;
            }
            var scenarios = contents.select("> .mt-4 > .accordion > .card");
            if (scenarios.isEmpty()) findings.add("REPORT-CASE: Repair hint: preserve every original rendered scenario under its class.");
            for (var scenario : scenarios) {
                var title = scenario.selectFirst("> .card-header .card-title > a.node > span");
                if (title == null || title.text().isBlank()) {
                    findings.add("REPORT-CASE: Repair hint: preserve the original scenario title under its rendered class.");
                    continue;
                }
                rendered.computeIfAbsent(caseKey(name.text(), title.text()), key -> new java.util.ArrayDeque<>()).add(scenario);
                ownedGroups += scenario.select(".atf-ui-assertions[data-atf-evidence-owner=ui], .atf-ui-assertions[data-atf-evidence-owner=api]").size();
                ownedImages += scenario.select("a[data-atf-screenshot=base64]").size();
            }
        }
        if (!audit.path("cases").isArray() || audit.path("cases").isEmpty())
            findings.add("REPORT-CASE: Repair hint: retain the original source-authored scenario inventory.");
        var ownedDigests = new HashSet<String>();
        for (var test : audit.path("cases")) {
            if (!test.path("testClass").isTextual() || !test.path("title").isTextual()) {
                findings.add("REPORT-CASE: Repair hint: retain the source-authored class and scenario title.");
                continue;
            }
            String key = caseKey(test.path("testClass").asText(), test.path("title").asText());
            var matches = rendered.get(key);
            if (matches == null || matches.isEmpty()) {
                findings.add("REPORT-CASE: Repair hint: restore the rendered scenario for " + test.path("testClass").asText() + " / " + test.path("title").asText() + '.');
                continue;
            }
            for (String finding : inspectCase(matches.removeFirst(), test, ownedDigests))
                findings.add(finding + " Case: " + test.path("testClass").asText() + " / " + test.path("title").asText() + '.');
        }
        if (rendered.values().stream().anyMatch(matches -> !matches.isEmpty()))
            findings.add("REPORT-CASE: Repair hint: retain exactly the original rendered scenarios, including repeated invocations.");
        if (ownedGroups != view.select(".atf-ui-assertions[data-atf-evidence-owner=ui], .atf-ui-assertions[data-atf-evidence-owner=api]").size()
                || ownedImages != view.select("a[data-atf-screenshot=base64]").size())
            findings.add("REPORT-CASE: Repair hint: keep every comparison and screenshot inside its original rendered scenario.");
        return List.copyOf(findings);
    }

    private static String caseKey(String testClass, String title) {
        return testClass.replaceAll("\\s+", " ").strip() + '\0' + title.replaceAll("\\s+", " ").strip();
    }

    private static List<String> inspectCase(Element scenario, JsonNode test, Set<String> ownedDigests) throws Exception {
        var findings = new ArrayList<String>();
        var groups = scenario.select(".atf-ui-assertions[data-atf-evidence-owner=ui], .atf-ui-assertions[data-atf-evidence-owner=api]");
        int index = 0;
        var expectedImages = new ArrayList<String>();
        for (var event : test.path("events")) {
            String image = event.path("screenshotSha256").asText();
            // The publisher embeds identical PNG bytes only at their first authored checkpoint.
            if (!image.isBlank() && ownedDigests.add(image)) expectedImages.add(image);
            if (event.path("kind").asText().equals("FAILURE")) {
                if (index >= groups.size()) { findings.add("REPORT-FAILURE: Repair hint: preserve the original diagnostic group."); continue; }
                var group = groups.get(index++);
                String type = event.path("failureType").asText();
                if (event.path("comparisons") instanceof com.fasterxml.jackson.databind.node.ArrayNode rows && !rows.isEmpty()) {
                    var diagnostics = rows.deepCopy();
                    diagnostics.addObject().put("name", "Failure cause").put("expected", "no failure").put("actual", type).put("passed", false);
                    compare(group, diagnostics, "ui", event.path("title").asText(), findings);
                    continue;
                }
                var cells = group.select("table.helm-validation-table > tbody > tr > td");
                type = type.substring(type.lastIndexOf('.') + 1);
                if (!checkpointOwns(group, "THEN " + event.path("title").asText()) || cells.size() != 4
                        || !cells.get(0).text().equals("Failure cause") || !cells.get(1).text().equals("no failure")
                        || !cells.get(2).text().contains(type) || !cells.get(3).text().equals("❌"))
                    findings.add("REPORT-FAILURE: Repair hint: preserve cause ownership and the rejected verdict.");
                continue;
            }
            if (!event.path("kind").asText().equals("VALIDATION")) continue;
            if (index >= groups.size()) { findings.add("REPORT-ROWS: Repair hint: restore every original UI/API comparison group."); break; }
            compare(groups.get(index++), event.path("comparisons"), "ui", event.path("title").asText(), findings);
            for (var exchange : event.path("exchanges")) {
                if (index >= groups.size()) { findings.add("REPORT-API: Repair hint: restore the original API validation group."); break; }
                compare(groups.get(index++), exchange.path("comparisons"), "api", event.path("title").asText(), findings);
            }
        }
        if (index != groups.size()) findings.add("REPORT-EXTRA: Repair hint: preserve exact source-to-HTML comparison cardinality.");
        var images = new ArrayList<String>();
        for (var image : scenario.select("a[data-atf-screenshot=base64]")) {
            String href = image.attr("href");
            if (!href.startsWith("data:image/png;base64,")) { findings.add("REPORT-PNG: Repair hint: retain the original inline PNG."); continue; }
            byte[] png = Base64.getDecoder().decode(href.substring("data:image/png;base64,".length()));
            images.add(java.util.HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(png)));
        }
        if (!images.equals(expectedImages)) findings.add("REPORT-PNG: Repair hint: match checkpoint screenshots in authored order, without borrowing another capture.");
        return List.copyOf(findings);
    }

    private static void compare(Element group, JsonNode expected, String owner, String title, List<String> findings) {
        if (!group.attr("data-atf-evidence-owner").equals(owner) || !checkpointOwns(group, "THEN " + title))
            findings.add("REPORT-OWNER: Repair hint: keep " + owner + " evidence under its authored checkpoint: " + title);
        var rows = group.select("table.helm-validation-table > tbody > tr");
        if (rows.size() != expected.size()) findings.add("REPORT-ROWS: Repair hint: preserve every authored comparison under " + title);
        for (int index = 0; index < Math.min(rows.size(), expected.size()); index++) {
            var cells = rows.get(index).select("td"); var source = expected.path(index);
            var wanted = List.of(preview(source.path("name").asText()), preview(source.path("expected").asText()),
                    preview(source.path("actual").asText()), source.path("passed").asBoolean() ? "✅" : "❌");
            if (!cells.stream().map(Element::text).toList().equals(wanted)) findings.add("REPORT-VALUES: Repair hint: restore source-authored expected/actual/verdict cells at " + title + " row " + index);
        }
    }

    private static boolean checkpointOwns(Element element, String title) {
        for (Element parent = element; parent != null; parent = parent.parent()) {
            if (!parent.hasClass("card")) continue;
            var header = parent.selectFirst("> .card-header .card-title > a.node > span");
            if (header != null && header.text().equals(title)) return true;
        }
        return false;
    }

    private static String preview(String text) {
        String normalized = text.replaceAll("\\s+", " ").strip();
        return normalized.length() > 240 ? normalized.substring(0, 239) + '…' : normalized;
    }
}
