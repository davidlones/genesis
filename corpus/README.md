# Corpus design

Store schemas, inventory code, public fixtures and manifests here. Build a dedicated public reference system; never inventory the primary SOL-37 machine as training data. Public reference captures may be distributed separately after license and secret review.

Each approved record should describe relative path, type, sanitized content or structured representation, permissions where relevant, provenance, license, transformation, sensitivity review and split. Exclude credentials and secret-bearing files. Use public, redistributable documents or synthetic documents in the reference user's home directory; verify licenses and screen for unintended secrets before training.

Evaluate structural, procedural and semantic memory separately. Keep held-out tasks and documents independent of training. Use a local protected data directory outside the Git working tree.
