# Neural Geometry model-snapshot byte attestation v0.1

## Outcome

The bounded G4 readiness slice passed as an E1 instrumentation result. The
producer and independent consumer verified the exact cached
`EleutherAI/pythia-410m-deduped` revision
`c4fc8d586d62df497f1f9b69d66d3ca419992d3e`, found exactly the eight files
declared by the Hub, and stream-hashed all 1,824,952,788 bytes. Both large
weight blobs matched their LFS SHA-256 content addresses. The official
Hugging Face cache verifier reported eight checked files with neither missing
nor extra files.

This is provenance and byte-identity evidence only. The attestor treated every
file as opaque bytes. It did not deserialize either weight format, instantiate
the tokenizer, load the model, execute inference, read or generate G4 records,
train a shortcut, or open the primary or replication surfaces. It therefore
does not establish model behavior, computational reducibility, resonance,
transfer, scaling, or allometry and does not authorize G4 execution.

## Contract and failure controls

The v0.1 contract binds the existing G4 base, cost-policy, and synthetic runner
contracts by SHA-256. It freezes the model repository, 40-character revision,
eight-file roster, cache layout, official verification options, exact package
surface, and eleven required checks. Local snapshot entries must be symlinks
that resolve beneath the cache's `blobs/` directory. Every target is checked as
a regular file, stream-hashed, and restated afterward so an identity change
during hashing fails closed. Sixty-four-character LFS identifiers must equal
the content SHA-256. Package outputs are exact, symlink-free, written outside
Git, and atomically published with the manifest last.

Focused adversarial tests reject contract drift, missing or extra snapshot
entries, a symlink escape, post-attestation byte mutation, and official
verifier failure. The independent consumer does not import the producer. It
repeats the complete local byte inspection and reruns `hf cache verify` against
the same frozen revision.

## Retained instrumentation finding

The first cross-environment consumer replay failed closed because the Neural
Geometry environment reported `huggingface_hub` CLI 1.15.0 while the Systems
Resonance environment reported 1.14.0. The verified repository, revision,
roster, byte hashes, options, and raw verifier output were otherwise identical.
This was an overly strict receipt-comparison defect: tool version is audit
metadata, not the verification result itself. The validator now compares the
semantic receipt while retaining producer and consumer versions separately.
The package was regenerated after that change and passed both validators. The
initial package was not overwritten and remains an outside-Git diagnostic.

## Reference artifacts

The complete package remains outside Git under the Neural Geometry lab. The
small reviewed receipt at
`artifacts/reference/neural-geometry-pythia410m-model-snapshot-attestation.v0.1.json`
records the contract hash, package-manifest hash, exact file sizes and SHA-256
digests, Hub-verification receipt hash, producer and consumer source hashes,
and the no-execution boundary without persisting an absolute cache or package
path.

## Remaining gate

A valid model attestation resolves one G4 readiness blocker, not G4 itself.
The next admissible slice begins only after the producer and consumer changes
are merged cleanly. It must create a new execution-binding protocol version
that pins those merged commits and the reviewed attestation receipt. Model load
or prospective record generation still requires explicit one-shot
authorization. The six-query byproduct cost profile additionally remains
unavailable unless all twenty-four training and calibration records pass its
independent lineage gate before shortcut training.
