# Corpus design

Store schemas, inventory code and synthetic fixtures here, not actual filesystem captures or personal documents.

Each approved record should describe relative path, type, sanitized content or structured representation, permissions where relevant, provenance, license, transformation, sensitivity review and split. Exclude credentials and secret-bearing files. Review user documents individually before training; model weights may memorize sensitive content and must be treated as potentially sensitive.

Evaluate structural, procedural and semantic memory separately. Keep held-out tasks and documents independent of training. Use a local protected data directory outside the Git working tree.
