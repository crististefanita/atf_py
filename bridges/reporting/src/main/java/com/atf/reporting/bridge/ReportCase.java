package com.atf.reporting.bridge;

import com.atf.reporting.bridge.Bridge.Outcome;
import com.atf.reporting.bridge.Bridge.UiAuditEvent;
import com.atf.reporting.bridge.Bridge.UiAuditSink;
import atf.reporting.contract.AtfAssertion;
import atf.reporting.contract.AtfGherkinKeyword;
import atf.reporting.contract.AtfReportStatus;
import atf.reporting.artifact.ReportArtifactProfile;
import atf.reporting.ui.UiExtentReportSession;
import atf.reporting.ui.model.AtfUiActionRecord;
import atf.reporting.ui.timing.UiPhaseExecution;
import atf.reporting.model.ReportObservation;
import atf.reporting.model.ReportField;
import java.util.Base64;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.security.MessageDigest;

/** Audits mechanics and comparisons without changing the caller's expectation. */
public final class ReportCase implements UiAuditSink, AutoCloseable {
    private final UiExtentReportSession.UiScenario scenario;
    private final String testClass;
    private final String title;
    private final String method;
    private final List<Map<String,Object>> audit = new ArrayList<>();
    private final List<ReportArtifactProfile.Phase> phases = new ArrayList<>();
    private final List<AtfUiActionRecord> pendingActions = new ArrayList<>();
    private List<ReportArtifactProfile.Evidence> evidence;
    private String phaseName;
    private UiExtentReportSession.UiPhase phase;
    private UiPhaseExecution timing;
    private boolean rejected;
    private boolean api;
    private boolean missingApiBody;
    private boolean phaseRejected;
    private boolean browserReleased;
    private boolean closed;
    private int comparisons;
    private int sequence;
    private Outcome finalOutcome;

    ReportCase(UiExtentReportSession.UiScenario scenario, String testClass, String title, String method) {
        this.scenario = scenario;
        this.testClass = testClass;
        this.title = title;
        this.method = method;
        startPhase("SETUP");
    }

    public void ready(String browser) {
        beginPreparation(browser);
        completePreparation();
    }

    public void beginPreparation(String browser) {
        recordStep("GIVEN Acquire configured browser", List.of(), AtfReportStatus.INFO);
        phase.step(AtfGherkinKeyword.GIVEN, "Acquire configured browser", browser, "", AtfReportStatus.INFO);
    }

    public void completePreparation() {
        endPhase(AtfReportStatus.PASS);
        startPhase("TEST BODY");
    }

    @Override public void accept(UiAuditEvent event) {
        if (closed) throw new IllegalStateException("Report case is closed");
        retain(event);
        api |= !event.exchanges().isEmpty();
        missingApiBody |= event.exchanges().stream().anyMatch(row -> row.responseJson().contains("\"capture\":\"unavailable\""));
        publish(event);
    }

    @Override public byte[] capture(java.util.function.Supplier<byte[]> observation) { return timing.capture(observation); }

    private void publish(UiAuditEvent event) {
        String png = event.screenshot().length == 0 ? "" : Base64.getEncoder().encodeToString(event.screenshot());
        var assertions = event.comparisons().stream()
                .map(row -> new AtfAssertion(row.name(), row.expected(), row.actual(), row.passed())).toList();
        if (event.kind() == UiAuditEvent.Kind.VALIDATION)
            comparisons += assertions.size() + event.exchanges().stream().mapToInt(row -> row.comparisons().size()).sum();
        boolean failed = event.failure() != null || event.comparisons().stream().anyMatch(row -> !row.passed())
                || event.exchanges().stream().anyMatch(row -> !row.passed());
        rejected |= failed;
        phaseRejected |= failed;
        if (event.kind() == UiAuditEvent.Kind.VALIDATION) {
            var validations = new ArrayList<ReportArtifactProfile.Assertions>();
            var uiStatus = event.comparisons().stream().allMatch(row -> row.passed()) ? AtfReportStatus.PASS : AtfReportStatus.FAIL;
            validations.add(new ReportArtifactProfile.Assertions("UI validation",
                    event.comparisons().stream().map(row -> new ReportArtifactProfile.Comparison(row.name(), row.passed())).toList(),
                    uiStatus));
            if (!event.exchanges().isEmpty()) validations.add(new ReportArtifactProfile.Assertions("API validation",
                    event.exchanges().stream().flatMap(row -> row.comparisons().stream())
                            .map(row -> new ReportArtifactProfile.Comparison(row.name(), row.passed())).toList(),
                    event.exchanges().stream().allMatch(Bridge.BrowserExchange::passed) ? AtfReportStatus.PASS : AtfReportStatus.FAIL));
            recordStep("THEN " + event.title(), validations, failed ? AtfReportStatus.FAIL : AtfReportStatus.PASS);
            phase.uiValidation(event.title(), event.target(), png, assertions, List.copyOf(pendingActions),
                    BrowserApiEvidence.project(event.exchanges()), atf.reporting.evidence.ReportScreenshotPolicy.CapturePoint.CHECKPOINT, uiStatus);
            pendingActions.clear();
        } else if (event.kind() == UiAuditEvent.Kind.FAILURE) {
            if (assertions.isEmpty()) {
                recordFailure(event.title());
                phase.failureEvidence(event.title(), event.target(), List.copyOf(pendingActions), event.failure(), png);
            } else {
                var diagnostics = new ArrayList<>(assertions);
                diagnostics.add(new AtfAssertion("Failure cause", "no failure", event.failure().getClass().getName(), false));
                recordStep("THEN " + event.title(), List.of(new ReportArtifactProfile.Assertions("UI validation",
                        diagnostics.stream().map(row -> new ReportArtifactProfile.Comparison(row.name(), false)).toList(),
                        AtfReportStatus.FAIL)), AtfReportStatus.FAIL);
                phase.uiValidation(event.title(), event.target(), png, diagnostics, List.copyOf(pendingActions),
                        atf.reporting.evidence.ReportScreenshotPolicy.CapturePoint.CHECKPOINT, AtfReportStatus.FAIL);
            }
            pendingActions.clear();
        } else {
            recordStep("WHEN " + event.title(), List.of(), AtfReportStatus.INFO);
            var action = new AtfUiActionRecord(++sequence, event.title(), event.target(), "operation completes",
                    "completed", event.elapsedNanos()/1_000_000, AtfReportStatus.PASS);
            pendingActions.add(action);
            phase.step(AtfGherkinKeyword.WHEN, event.title(), event.target(), "", List.of(), List.of(action), AtfReportStatus.INFO);
        }
    }

    public void failure(String title, Throwable cause, byte[] screenshot) {
        retain(new UiAuditEvent(UiAuditEvent.Kind.FAILURE, title, "test lifecycle", List.of(),
                screenshot == null ? new byte[0] : screenshot, 0, cause, List.of()));
        rejected = true;
        phaseRejected = true;
        String png = screenshot == null || screenshot.length == 0 ? "" : Base64.getEncoder().encodeToString(screenshot);
        recordFailure(title);
        phase.failureEvidence(title, "test lifecycle", List.copyOf(pendingActions), cause, png);
        pendingActions.clear();
    }

    public void beginCleanup(Outcome bodyOutcome) {
        if (!pendingActions.isEmpty()) {
            if (bodyOutcome == Outcome.SKIP) retainSkippedActions();
            else failure("Unvalidated completed actions",
                    new IllegalStateException("Completed actions have no following business comparison"), null);
        }
        endPhase(rejected ? AtfReportStatus.FAIL : AtfReportStatus.valueOf(bodyOutcome.name()));
        startPhase("TEARDOWN");
    }

    public void released(String browser) {
        recordStep("AND Release configured browser", List.of(), AtfReportStatus.INFO);
        phase.step(AtfGherkinKeyword.AND, "Release configured browser", browser, "", AtfReportStatus.INFO);
        browserReleased = true;
    }
    private void retainSkippedActions() {
        var names = List.of("Sequence", "Operation", "Target", "Expected completion", "Observed completion", "Elapsed", "Business verdict");
        for (var action : pendingActions) {
            String label = "Skipped completed mechanic #" + action.sequence();
            var fields = List.of(new ReportField(names.get(0), Integer.toString(action.sequence())),
                    new ReportField(names.get(1), action.operation()), new ReportField(names.get(2), action.target()),
                    new ReportField(names.get(3), action.expected()), new ReportField(names.get(4), action.observed()),
                    new ReportField(names.get(5), action.durationText()), new ReportField(names.get(6), "Not evaluated: invocation skipped"));
            evidence.add(new ReportArtifactProfile.Observation(label, names, List.of()));
            phase.observation(new ReportObservation(label, fields, List.of(), List.of()));
        }
        pendingActions.clear();
    }

    public void skipped(String reason) {
        recordStep("BUT Invocation skipped", List.of(), AtfReportStatus.SKIP);
        phase.outcome(AtfGherkinKeyword.BUT, "Invocation skipped", reason, AtfReportStatus.SKIP);
    }

    public Outcome finish(Outcome requested) {
        if (closed) return finalOutcome;
        if (requested == Outcome.PASS && comparisons == 0) {
            failure("Missing auditable validation", new AssertionError("A UI test requires at least one reported business comparison"), null);
        }
        finalOutcome = rejected ? Outcome.FAIL : requested;
        AtfReportStatus status = AtfReportStatus.valueOf(finalOutcome.name());
        endPhase(phaseRejected ? AtfReportStatus.FAIL : AtfReportStatus.PASS);
        scenario.complete(status);
        scenario.close();
        closed = true;
        return finalOutcome;
    }

    private void recordStep(String label, List<ReportArtifactProfile.Assertions> validations, AtfReportStatus status) {
        // The published renderer represents a UI step as a request-shaped card, with no HTTP requirement.
        evidence.add(new ReportArtifactProfile.HttpExchange(label, false, false, List.of(), validations, status));
    }
    private void recordFailure(String label) {
        recordStep("THEN " + label, List.of(new ReportArtifactProfile.Assertions("Failure evidence",
                List.of(new ReportArtifactProfile.Comparison("Failure cause", false)), AtfReportStatus.FAIL)), AtfReportStatus.FAIL);
    }
    ReportArtifactProfile.Scenario inventory() {
        if (!closed) throw new IllegalStateException("An unfinished invocation has no terminal inventory");
        return new ReportArtifactProfile.Scenario(testClass, title, AtfReportStatus.valueOf(finalOutcome.name()), phases);
    }

    Map<String,Object> audit() {
        return Map.of("testClass", testClass, "method", method, "title", title, "outcome", finalOutcome.name(),
                "releaseStatus", browserReleased ? "RELEASED" : "UNCONFIRMED", "events", List.copyOf(audit));
    }

    boolean hasApi() { return api; }
    boolean rejectedCaptureGap() { return rejected && missingApiBody; }

    private void retain(UiAuditEvent event) {
        String screenshotDigest = "";
        try {
            if (event.screenshot().length > 0) screenshotDigest = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(event.screenshot()));
        } catch (java.security.NoSuchAlgorithmException unavailable) { throw new IllegalStateException("SHA-256 is required", unavailable); }
        audit.add(Map.of("phase", phaseName, "kind", event.kind().name(), "title", event.title(), "target", event.target(),
                "elapsedNanos", event.elapsedNanos(), "comparisons", event.comparisons(), "exchanges", event.exchanges(),
                "screenshotSha256", screenshotDigest, "failureType", event.failure() == null ? "" : event.failure().getClass().getName()));
    }
    private void startPhase(String title) {
        phaseName = title; evidence = new ArrayList<>(); phaseRejected = false; pendingActions.clear();
        phase = scenario.startPhase(title); timing = phase.measureExecution();
    }
    private void endPhase(AtfReportStatus status) {
        phases.add(new ReportArtifactProfile.Phase(phaseName, status, evidence));
        phase.complete(status); phase.close();
    }
    @Override public void close() {
        if (!closed) {
            failure("Invocation was not completed", new IllegalStateException("A report case must receive its terminal outcome"), null);
            finish(Outcome.FAIL);
        }
    }
}
