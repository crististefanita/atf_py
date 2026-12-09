package com.atf.governance.bridge;

import atf.governance.evidence.CanonicalFiles;
import atf.governance.evidence.GitPinnedFiles;
import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.concurrent.TimeUnit;

/** Bridges the native qualification receipt to the same committed-file verifier as Java J8. */
public final class SourceInputAudit {
    private static final String PROFILE = "config/execution-owners.json";
    private static final String POLICY = "selected-owner-inputs-v2";
    private static final ObjectMapper JSON = new ObjectMapper().enable(JsonParser.Feature.STRICT_DUPLICATE_DETECTION);
    private static final Set<String> GENERATED = Set.of("bin", "obj", "target", "dist", "__pycache__", "node_modules");
    private static final GitPinnedFiles.Policy GIT_POLICY =
            new GitPinnedFiles.Policy(GitPinnedFiles.Mode.CURRENT, 1024, 32 * 1024 * 1024, Duration.ofSeconds(60));

    record Request(String root, String selection, Snapshot expected, boolean sourceOnly, boolean afterBuild) { }
    record Profile(List<String> files, Map<String, List<String>> trees, Map<String, List<String>> selections,
                   List<String> runtimeFiles, Map<String, List<String>> runtimeTrees) { }
    record Snapshot(String inputPolicy, String sourceCommit, String selection,
                    Map<String, String> sourceInputs, Map<String, String> runtimeInputs) { }

    private SourceInputAudit() { }

    public static void main(String[] args) throws Exception {
        try {
            GovernancePublication.verify(GitPinnedFiles.class, JSON);
            var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            var request = JSON.readValue(input.readLine(), Request.class);
            var root = Path.of(request.root()).toRealPath();
            var profile = JSON.readValue(Files.readString(file(root, PROFILE)), Profile.class);
            var selected = profile.selections().get(request.selection());
            if (selected == null || selected.isEmpty()) throw invalid("unknown or empty selection " + request.selection());
            var expected = request.expected();
            if (expected != null && (!POLICY.equals(expected.inputPolicy()) || !request.selection().equals(expected.selection())))
                throw invalid("the source receipt has the wrong policy or selection");

            var source = new TreeMap<String, String>();
            for (String path : profile.files()) source.put(path, CanonicalFiles.digest(file(root, path)));
            source.put(PROFILE, CanonicalFiles.digest(file(root, PROFILE)));
            for (String path : selected) source.put(path, CanonicalFiles.digest(file(root, path)));
            collect(root, profile.trees(), GENERATED, source);
            var runtime = new TreeMap<String, String>();
            if (!request.sourceOnly()) {
                for (String path : profile.runtimeFiles()) runtime.put(path, CanonicalFiles.digest(file(root, path)));
                collect(root, profile.runtimeTrees(), Set.of(), runtime);
                if (runtime.isEmpty()) throw invalid("the materialized execution inputs are missing");
            }

            String commit = expected == null ? head(root) : expected.sourceCommit();
            if (commit == null || !commit.matches("[0-9a-f]{40,64}")) throw invalid("an immutable Git commit is required");
            if (expected != null) {
                match("source", source, expected.sourceInputs());
                if (!request.afterBuild()) match("runtime", runtime, expected.runtimeInputs());
                else if (request.sourceOnly() || !Map.of().equals(expected.runtimeInputs()))
                    throw invalid("the post-build capture requires a source-only baseline");
            } else if (request.afterBuild()) {
                throw invalid("the post-build capture requires a source-only baseline");
            }
            var differences = GitPinnedFiles.verify(root, commit, source, GIT_POLICY);
            if (!differences.isEmpty()) throw invalid("source differs from " + commit + ": " + differences.getFirst());
            System.out.write(JSON.writeValueAsBytes(new Snapshot(POLICY, commit, request.selection(), source, runtime)));
        } catch (IllegalArgumentException | IOException failure) {
            System.err.print("REPORT-SOURCE: " + failure.getMessage());
            System.exit(1);
        }
    }

    private static void collect(Path root, Map<String, List<String>> trees, Set<String> ignored,
                                Map<String, String> result) throws IOException {
        for (var tree : trees.entrySet()) {
            Path directory = root.resolve(tree.getKey());
            if (!CanonicalFiles.validRelative(tree.getKey()) || !Files.isDirectory(directory)
                    || !directory.toRealPath().equals(directory)) throw invalid("restore owned directory " + tree.getKey());
            boolean populated = false;
            for (var entry : CanonicalFiles.inventory(directory, ignored)) {
                if (entry.escaped()) throw invalid("input escapes its owner " + tree.getKey());
                if (entry.directory() || tree.getValue().stream().noneMatch(entry.path().getFileName().toString()::endsWith)) continue;
                String path = root.relativize(entry.path()).toString().replace('\\', '/');
                result.put(path, CanonicalFiles.digest(file(root, path)));
                populated = true;
            }
            if (!populated) throw invalid("restore nonempty owner " + tree.getKey());
        }
    }

    private static Path file(Path root, String relative) throws IOException {
        Path file = CanonicalFiles.resolve(root, relative);
        if (!Files.isRegularFile(file) || !file.toRealPath().equals(root.resolve(relative)))
            throw invalid("restore the original regular file " + relative);
        return file;
    }

    private static void match(String label, Map<String, String> current, Map<String, String> recorded) {
        if (recorded == null) throw invalid("the " + label + " inventory is missing");
        var paths = new TreeSet<>(current.keySet());
        paths.addAll(recorded.keySet());
        for (String path : paths) {
            if (!java.util.Objects.equals(recorded.get(path), current.get(path)))
                throw invalid(label + " inventory or bytes differ at " + path);
        }
    }

    private static String head(Path root) throws IOException, InterruptedException {
        var process = new ProcessBuilder("git", "rev-parse", "--verify", "HEAD")
                .directory(root.toFile()).redirectError(ProcessBuilder.Redirect.DISCARD).start();
        try {
            if (!process.waitFor(30, TimeUnit.SECONDS) || process.exitValue() != 0)
                throw invalid("cannot resolve the producing Git commit");
            return new String(process.getInputStream().readAllBytes(), StandardCharsets.US_ASCII).strip();
        } finally {
            if (process.isAlive()) process.destroyForcibly();
        }
    }

    private static IllegalArgumentException invalid(String message) { return new IllegalArgumentException(message); }
}
