package com.atf.governance.bridge;

import atf.core.files.AtfJavaSourceReferences;
import atf.governance.LibraryIdentity;
import atf.governance.publication.PublishedLibrary;
import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Path;

/** Admit the identical frozen library pair for both governance entry points. */
final class GovernancePublication {
    static final String KIT = "atf.api:atf-governance-kit:1.0.0-g14";
    private static final String CORE = "atf.api:atf-core:1.0.0-c6";

    record Pins(PublishedLibrary.Pair governance, PublishedLibrary.Pair lexicalCore) { }

    private GovernancePublication() { }

    static void verify(Class<?> entryPoint, ObjectMapper json) throws Exception {
        var owner = Path.of("").toRealPath();
        Pins pins = json.readerFor(Pins.class)
                .with(JsonParser.Feature.STRICT_DUPLICATE_DETECTION)
                .without(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                .readValue(owner.resolve("lib/publications.json").toFile());
        if (!KIT.equals(pins.governance().coordinate()) || !CORE.equals(pins.lexicalCore().coordinate()))
            throw new IllegalArgumentException("GOV-PUBLICATION: select the declared Governance Kit and lexical Core pairs");
        PublishedLibrary.verifyPair(owner, pins.governance(), LibraryIdentity.loaded(entryPoint));
        PublishedLibrary.verifyPair(owner, pins.lexicalCore(), LibraryIdentity.loaded(AtfJavaSourceReferences.class));
    }
}
