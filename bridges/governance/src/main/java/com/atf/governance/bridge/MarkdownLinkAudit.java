package com.atf.governance.bridge;

import atf.governance.ProjectScope;
import atf.governance.documentation.DocumentationGovernanceSupport.Violation;
import atf.governance.documentation.links.DocumentationLocalLinks;
import atf.governance.documentation.profiled.DocumentationParityRules;
import atf.governance.documentation.profiled.EditionLanguageRules;
import atf.governance.markdown.MarkdownSource;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.regex.Pattern;

/** Runs shared documentation rules over an explicit Markdown inventory. */
public final class MarkdownLinkAudit {
    private static final ObjectMapper JSON = new ObjectMapper();

    private static final EditionLanguageRules.Profile EDITIONS = new EditionLanguageRules.Profile(
            new DocumentationParityRules.Profile(true, true, true, false), Pattern.compile("[ăâîșțĂÂÎȘȚ]"),
            Pattern.compile("^(?:#|\\||<)"), 90, List.of(Pattern.compile("\\]\\(([^)]+)\\)")));

    record Request(String root, List<String> documents, String englishRoot, List<String> cohesionSources) { }
    record Finding(String rule, String path, String message, String hint) { }
    record Result(String coordinate, int documents, List<Finding> findings) { }

    private MarkdownLinkAudit() { }

    public static void main(String[] args) throws Exception {
        GovernancePublication.verify(DocumentationLocalLinks.class, JSON);

        var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var request = JSON.readValue(input.readLine(), Request.class);
        var root = Path.of(request.root()).toRealPath();
        var scope = ProjectScope.required(root, request.documents());
        var findings = new ArrayList<Finding>();
        if (request.cohesionSources() != null) {
            GovernancePublication.verify(atf.governance.packages.PackageCohesionRules.class, JSON);
            findings.addAll(DirectoryCohesion.inspect(root, request.cohesionSources(), request.documents()));
        }
        var translated = new LinkedHashMap<String, String>();
        for (var file : scope.files()) {
            if (!file.getFileName().toString().endsWith(".md"))
                throw new IllegalArgumentException("GOV-DOC-SCOPE: only Markdown files belong in this audit");
            String text = Files.readString(file);
            var source = MarkdownSource.parse(text);
            String relative = root.relativize(file).toString().replace('\\', '/');
            if (request.englishRoot() != null) translated.put(relative, text);
            DocumentationProfile.inspect(root, relative, source).forEach(check -> findings.add(new Finding(check.code(), relative,
                    "Line " + check.line() + ": " + check.observed(), check.hint())));
            var links = new ArrayList<Violation>();
            DocumentationLocalLinks.validate(file, root, source.visibleLines(), DocumentationLocalLinks.Profile.references(), links);
            links.forEach(link -> findings.add(new Finding(link.code(), link.file().toString().replace('\\', '/'),
                    "Line " + link.line() + ": " + link.finding(), link.fix())));
        }
        if (request.englishRoot() != null) {
            var englishRoot = Path.of(request.englishRoot()).toRealPath();
            var englishScope = ProjectScope.required(englishRoot, request.documents());
            var english = new LinkedHashMap<String, String>();
            for (var file : englishScope.files()) english.put(englishRoot.relativize(file).toString().replace('\\', '/'), Files.readString(file));
            for (var finding : EditionLanguageRules.inspect(english, translated, EDITIONS)) {
                var check = finding.check();
                String rule = check.code().equals("DOC-TRANSLATION") ? "EDITION-LANGUAGE" : "EDITION-STRUCTURE";
                findings.add(new Finding(rule, finding.path(), "Line " + check.line() + ": " + check.observed(), check.hint()));
            }
        }
        var result = new Result(GovernancePublication.KIT, scope.files().size(), List.copyOf(findings));
        JSON.writeValue(new OutputStreamWriter(System.out, StandardCharsets.UTF_8), result);
    }
}
