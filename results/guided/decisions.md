# Guided decisions
User confirmation, verbatim:

> My three source checks: everything matched.

The user approved proceeding with the frozen plan.md after checking the source. It fixes campus groups, fields, credential, measure, equal campus weight, three-school threshold, subtraction order, separate missingness states and the common-campus sensitivity. The documented Ohio State reporting unit is counted once in the selected public group.

Implementation choices: write a 28-record long TSV, preserve raw tokens and CSV record numbers, use JSON for exact counts and calculations, and supply a short Markdown interpretation. Count source records sequentially by campus, credential, field and numeric availability. Store independent verification as a tab-separated text file. Pair Ivy and public IDs by list position solely for display. Blank amount cells represent unavailability; a present but suppressed/missing record still carries its source row. Blank public IDs on the final two lines are padding. Each source row number includes the header as row 1.

The analysis read the extracted CSV. The independent extractor read the CSV member directly from the pinned ZIP and used only the protocol for its campus and filter constants. Reconciliation ran after both artifacts existed. Preserve evidence by creating new versioned paths for corrections.
