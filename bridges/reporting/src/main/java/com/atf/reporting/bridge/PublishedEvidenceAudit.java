package com.atf.reporting.bridge;

import com.atf.reporting.ReportEvidenceReview;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Path;
import java.util.ArrayList;

/** Revalidates the original report and its sibling audit without regenerating either file. */
public final class PublishedEvidenceAudit {
    private PublishedEvidenceAudit() { }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("Supply the owned Extent run directory");
        var directory = Path.of(args[0]).toRealPath();
        var html = directory.resolve("extent-report.html");
        var json = new ObjectMapper();
        var audit = json.readTree(directory.resolve("audit.json").toFile());
        var findings = new ArrayList<>(ReportEvidenceReview.publishedContract(html));
        findings.addAll(ReportEvidenceReview.inspect(html, audit));
        System.out.println(json.writeValueAsString(findings));
    }
}
