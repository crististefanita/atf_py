package com.atf.reporting.bridge;

import com.atf.reporting.bridge.Bridge.Closeables;
import com.atf.reporting.bridge.Bridge.RunConfiguration;
import com.atf.reporting.ReportEvidenceReview;
import atf.reporting.artifact.ReportArtifactInspector;
import atf.reporting.artifact.ReportArtifactProfile;
import atf.reporting.configuration.ReportEnvironmentField;
import atf.reporting.configuration.ReportEnvironmentSnapshot;
import atf.reporting.console.AtfConsoleSink;
import atf.reporting.evidence.ReportScreenshotPolicy;
import atf.reporting.evidence.profile.ReportEvidenceProfile;
import atf.reporting.ui.UiExtentReportOptions;
import atf.reporting.ui.UiExtentReportSession;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.DigestInputStream;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Consumer composition over the published renderer and an independent source evidence inventory. */
public final class ReportRun implements AutoCloseable {
    public static final String FILE_NAME = "extent-report.html";
    private final RunConfiguration configuration;
    private final UiExtentReportSession session;
    private final List<ReportCase> cases = new ArrayList<>();
    private final Instant started = Instant.now();
    private boolean closed;
    private String originalDigest;

    public ReportRun(RunConfiguration configuration, String suiteName) {
        this.configuration = configuration;
        Path directory = configuration.reportDirectory().resolve(configuration.engine().id() + '-' + UUID.randomUUID());
        try {
            Files.createDirectories(configuration.reportDirectory());
            Files.createDirectory(directory);
        } catch (IOException failure) {
            throw new IllegalStateException("Cannot reserve a fresh Extent report directory", failure);
        }
        var profile = ReportEvidenceProfile.forScreenshotPolicy(ReportScreenshotPolicy.EACH_CHECKPOINT);
        var environment = ReportEnvironmentSnapshot.builder()
                .put(ReportEnvironmentField.ENVIRONMENT, "Configured web target")
                .put(ReportEnvironmentField.SUITE, suiteName)
                .put(ReportEnvironmentField.UI_HOST, configuration.baseUrl().toString())
                .put(ReportEnvironmentField.CLIENT, configuration.engine().id())
                .put(ReportEnvironmentField.HEADLESS, Boolean.toString(configuration.headless()))
                .put(ReportEnvironmentField.VIEWPORT, configuration.width() + " x " + configuration.height())
                .put(ReportEnvironmentField.UI_TIMEOUT, configuration.timeout().toString())
                .put(ReportEnvironmentField.REPORTING, "Extent HTML").build();
        session = UiExtentReportSession.openConfigured(UiExtentReportOptions.builder(directory)
                .fileName(FILE_NAME).timestampEnabled(false).console(AtfConsoleSink.noOp())
                .evidenceProfile(profile).environment(environment).build());
    }

    public RunConfiguration configuration() { return configuration; }
    public Path path() { return session.reportPath(); }

    public ReportCase openCase(String testClass, String testPackage, String title, String method) {
        if (closed) throw new IllegalStateException("Report run is closed");
        var scenario = session.startScenario(testClass, testPackage, title,
                List.of("UI", "pytest", configuration.engine().id()));
        var report = new ReportCase(scenario, testClass, title, method);
        cases.add(report);
        return report;
    }

    @Override public void close() {
        if (closed) return;
        closed = true;
        var resources = new ArrayList<AutoCloseable>(cases);
        resources.add(session);
        Closeables.closeAll(resources.toArray(AutoCloseable[]::new));
        originalDigest = digest(path());
        retainAudit();
        inspectCandidate(path());
    }

    public void inspectCandidate(Path candidate) {
        if (!closed) throw new IllegalStateException("Close the evidence inventory before inspecting a candidate");
        if (!digest(candidate).equals(originalDigest)) throw new IllegalStateException("REPORT-ORIGIN: restore the original publisher bytes");
        var profile = new ReportArtifactProfile(ReportArtifactProfile.Renderer.EXTENT,
                cases.stream().map(ReportCase::inventory).toList());
        boolean nestedApi = cases.stream().anyMatch(ReportCase::hasApi);
        var inspection = nestedApi ? ReportArtifactInspector.inspectFresh(candidate, started)
                : ReportArtifactInspector.inspectFresh(candidate, started, profile).artifact();
        var violations = inspection.violations().stream().filter(rule -> !(rule.equals("request response evidence split")
                && nestedApi && cases.stream().filter(ReportCase::hasApi).allMatch(ReportCase::rejectedCaptureGap))).toList();
        if (!violations.isEmpty()) throw new IllegalStateException("Published report contract failed: " + violations
                + "; Repair hint: compare the source-authored UI inventory with the original HTML. Check phase, step and comparison ownership, then verify the pinned library pair.");
        try {
            var findings = ReportEvidenceReview.inspect(candidate, new ObjectMapper().valueToTree(audit()));
            if (!findings.isEmpty()) throw new IllegalStateException(String.join("\n", findings));
        } catch (IllegalStateException failure) {
            throw failure;
        } catch (Exception failure) {
            throw new IllegalStateException("REPORT-EVIDENCE: restore a parseable original Tests view", failure);
        }
    }

    private Map<String, Object> audit() {
        return Map.of("schemaVersion", 2, "engine", configuration.engine().id(), "runId", path().getParent().getFileName().toString(),
                "viewportWidth", configuration.width(),
                "viewportHeight", configuration.height(), "htmlSha256", originalDigest, "cases", cases.stream().map(ReportCase::audit).toList());
    }

    private void retainAudit() {
        try {
            Files.writeString(path().resolveSibling("audit.json"), new ObjectMapper().writeValueAsString(audit()) + "\n");
        } catch (IOException failure) {
            throw new IllegalStateException("Cannot retain source-authored report evidence", failure);
        }
    }

    private static String digest(Path file) {
        try {
            var digest = MessageDigest.getInstance("SHA-256");
            try (var input = new DigestInputStream(Files.newInputStream(file), digest)) {
                input.transferTo(OutputStream.nullOutputStream());
            }
            return HexFormat.of().formatHex(digest.digest());
        } catch (IOException | java.security.NoSuchAlgorithmException failure) {
            throw new IllegalStateException("Cannot fingerprint the original report", failure);
        }
    }
}
