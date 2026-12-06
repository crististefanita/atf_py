package com.atf.reporting.bridge;

import atf.reporting.api.ReportAuthMethod;
import atf.reporting.api.ReportAuthObservation;
import atf.reporting.api.ReportAuthSource;
import atf.reporting.api.ReportRequest;
import atf.reporting.api.ReportResponse;
import atf.reporting.api.ReportTransportProvenance;
import atf.reporting.api.evidence.ReportBodyAvailability;
import atf.reporting.api.request.ReportRequestHeaders;
import atf.reporting.contract.AtfAssertion;
import atf.reporting.contract.AtfReportStatus;
import atf.reporting.model.ReportExecutionEvidence;
import atf.reporting.ui.validation.UiApiValidationEvidence;
import java.time.Duration;
import java.util.List;
import java.util.Map;

/** Presents enrolled browser observations through the reporting publication's typed API. */
final class BrowserApiEvidence {
    private BrowserApiEvidence() { }

    static UiApiValidationEvidence project(List<Bridge.BrowserExchange> observations) {
        return new UiApiValidationEvidence(List.of(), observations.stream().map(BrowserApiEvidence::project).toList());
    }

    private static UiApiValidationEvidence.Exchange project(Bridge.BrowserExchange observation) {
        var request = ReportRequest.builder(observation.method(), observation.url().getPath())
                .headers(ReportRequestHeaders.observed(Map.of()))
                .authProfile("browser-observation")
                .authentication(new ReportAuthObservation(ReportAuthMethod.OTHER_UNKNOWN, ReportAuthSource.NONE))
                .body(observation.requestJson(), availability(observation.requestJson())).build();
        var duration = Duration.ofNanos(observation.elapsedNanos());
        var headers = observation.contentType().isBlank() ? Map.<String, String>of() : Map.of("content-type", observation.contentType());
        var response = new ReportResponse(observation.status(), observation.responseJson(), headers,
                duration, observation.url().toString(), availability(observation.responseJson()));
        var evidence = new ReportExecutionEvidence(response, 1, duration, List.of(), List.of(), request, ReportTransportProvenance.LIVE_HTTP);
        var comparisons = observation.comparisons().stream()
                .map(row -> new AtfAssertion(row.name(), row.expected(), row.actual(), row.passed())).toList();
        return new UiApiValidationEvidence.Exchange(evidence, comparisons,
                observation.passed() ? AtfReportStatus.PASS : AtfReportStatus.FAIL);
    }

    private static ReportBodyAvailability availability(String body) {
        if (body.isBlank()) return ReportBodyAvailability.ABSENT;
        return body.contains("\"capture\":\"unavailable\"") ? ReportBodyAvailability.NOT_CAPTURED : ReportBodyAvailability.AVAILABLE;
    }
}
