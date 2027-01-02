# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Aligner registry (Plan 1.5 / S4). Maps a config adapter name to its class."""

from __future__ import annotations

from fabench.aligners.base import AlignerAdapter
from fabench.config import AlignerSpec

_REGISTRY = {
    "torchaudio_fa": "fabench.aligners.torchaudio_fa:TorchaudioFA",
    "charsiu": "fabench.aligners.charsiu:Charsiu",
    "whisperx": "fabench.aligners.whisperx:WhisperX",
    # An ASR checkpoint's own CTC head (Reson8/Rumble-2-Flash), word level only.
    "rumblex": "fabench.aligners.rumblex:Rumblex",
    "mfa": "fabench.aligners.mfa:MFA",
    "bfa": "fabench.aligners.bfa:BFA",
    "maps": "fabench.aligners.maps:MAPS",
    "olign": "fabench.aligners.olign:Olign",
    # Qwen3-ForcedAligner-0.6B: a real forced aligner (audio + reference
    # transcript -> word times), NOT the Qwen3-ASR model of a similar name.
    "qwen3_fa": "fabench.aligners.qwen3_fa:Qwen3FA",
    "spx_pro": "fabench.aligners.spx_pro.adapter:SPXPro",
    # stable-ts: Whisper with stabilised timestamps, driven through its
    # align() API on the reference transcript -- track 1, word tier only.
    "stable_ts": "fabench.aligners.stable_ts:StableTS",
    # ElevenLabs forced alignment: the Scribe account's endpoint that is HANDED
    # the reference words, so it is a genuine track-1 aligner on the word tier,
    # beside its own track-2 row `elevenlabs`. HTTPS, no venv, like the cloud
    # ASRs below, whose cache and spend cap it shares.
    "elevenlabs_fa": "fabench.aligners.elevenlabs_fa:ElevenLabsFA",
    # Yarn Quebec forced alignment (https://quebec.yarn.so/align): given audio
    # and the reference transcript, returns word start/end times. Track 1, word
    # tier, commercial HTTPS endpoint sharing CloudASR's cache and spend cap.
    "quebec": "fabench.aligners.quebec:Quebec",
    # Olign v1, Olewave's job API, given the reference transcript. Its
    # one-step Track 2 row, which recognizes the words itself, is olign_v1_asr.
    "olign_v1": "fabench.aligners.olign_v1:OlignV1",
    # TIMESTAMPED ASRs. They satisfy the aligner interface so the scoring
    # path can drive them, but they IGNORE the reference transcript and
    # decode their own -- their rows mix recognition with timing error and
    # must not be ranked head-to-head against aligners. Registered here
    # because this is the adapter registry; the semantics live in
    # fabench.timestamp_asrs and evals/timestamp_asrs/.
    "crisperwhisper": "fabench.timestamp_asrs.crisperwhisper:CrisperWhisper",
    # Same model, FORCED-ALIGNMENT mode: it ships a native forced_align(),
    # so it is a genuine track-1 aligner, not an ASR in an aligner table.
    "crisperwhisper_fa": "fabench.aligners.crisperwhisper_fa:CrisperWhisperFA",
    "parakeet_tdt": "fabench.timestamp_asrs.parakeet_tdt:ParakeetTDT",
    # Decodes with a speech LLM, then its own CTC head force-aligns the words.
    "nemotron_transcribe": "fabench.timestamp_asrs.nemotron_transcribe:NemotronTranscribe",
    # Decodes its own words, then times them with Qwen3-ForcedAligner-0.6B
    # -- the same checkpoint scored as `qwen3_fa` in track 1.
    "qwen3_asr": "fabench.timestamp_asrs.qwen3_asr:Qwen3ASR",
    "whisper3": "fabench.timestamp_asrs.whisper3:Whisper3",
    "torchaudio_asr": "fabench.timestamp_asrs.torchaudio_asr:TorchAudioASR",
    "whisperx_asr": "fabench.timestamp_asrs.whisperx_asr:WhisperXASR",
    # whisper-timestamped: Whisper plus cross-attention DTW, one step only.
    "whisper_ts": "fabench.timestamp_asrs.whisper_ts:WhisperTS",
    # Granite Speech 4.1 2B-plus: a speech LLM that writes each word's end
    # time into its own transcript, one step.
    "granite_speech_plus": "fabench.timestamp_asrs.granite_speech_plus:GraniteSpeechPlus",
    # Cohere Transcribe 2.0: words from its decoder, times from the CTC and
    # word boundary heads of the same checkpoint, in one call. The same
    # checkpoint handed the reference transcript is a track-1 aligner,
    # cohere_transcribe_fa, from one worker and one venv.
    "cohere_transcribe": "fabench.timestamp_asrs.cohere_transcribe:CohereTranscribe",
    "cohere_transcribe_fa": "fabench.aligners.cohere_transcribe_fa:CohereTranscribeFA",
    # COMMERCIAL timestamped ASRs, one step. HTTPS endpoints, no venv and no
    # SDK -- see fabench/timestamp_asrs/cloud/. Their rows are marked
    # `access: commercial` in the recipe because the model behind an endpoint
    # can change without a version, so they are reported apart from the
    # open-weight track rather than mixed into one leaderboard.
    "deepgram": "fabench.timestamp_asrs.cloud:Deepgram",
    "assemblyai": "fabench.timestamp_asrs.cloud:AssemblyAI",
    "elevenlabs": "fabench.timestamp_asrs.cloud:ElevenLabs",
    "google_stt": "fabench.timestamp_asrs.cloud:GoogleSTT",
    "speechmatics": "fabench.timestamp_asrs.cloud:Speechmatics",
    "ibm": "fabench.timestamp_asrs.cloud:IBMWatson",
    "aws": "fabench.timestamp_asrs.cloud:AWSTranscribe",
    "azure": "fabench.timestamp_asrs.cloud:AzureSpeech",
    "gemini": "fabench.timestamp_asrs.cloud:GeminiTranscribe",
    "olign_v1_asr": "fabench.timestamp_asrs.cloud:OlignV1ASR",
    "neufa": "fabench.aligners.neufa:NeuFA",
    # Phone tier, mode B only -- its English path requires the phone
    # sequence; text goes through a Dutch G2P. See the adapter docstring.
    "falcon": "fabench.aligners.falcon:Falcon",
    # UnitY2's alignment extractor: word tier only, 20ms unit frames.
    "unity2": "fabench.aligners.unity2:UnitY2",
    # NeMo Forced Aligner: Viterbi over a NeMo CTC model's posteriors.
    # Word tier only -- its token tier is subword text, not phones.
    "nemo_fa": "fabench.aligners.nemo_fa:NemoFA",
    # PocketSphinx in forced-alignment mode: an HMM aligner not built on Kaldi.
    "pocketsphinx": "fabench.aligners.pocketsphinx:PocketSphinx",
    "nyra_fa": "fabench.aligners.nyra_fa:NyraFA",
    # FuseAlign as Zyphra packages it (fusealign_hub): per-word start, end and
    # presence from a joint audio/text transformer, word tier only.
    "fusealign_hub": "fabench.aligners.fusealign_hub:FuseAlignHub",
    # Fairforth Align: a 20M character CTC model, run as int8 ONNX on CPU by
    # the fairforth-align package. Word tier only.
    "fairforth_align": "fabench.aligners.fairforth_align:FairforthAlign",
    # Ciada: small networks score each sound's edges, dynamic program over the
    # transcript. CPU, word tier only.
    "ciada": "fabench.aligners.ciada:Ciada",
}


def get_adapter(spec: AlignerSpec) -> AlignerAdapter:
    if spec.adapter not in _REGISTRY:
        raise KeyError(f"no adapter {spec.adapter!r}; known: {sorted(_REGISTRY)}")
    module_path, cls_name = _REGISTRY[spec.adapter].split(":")
    import importlib

    mod = importlib.import_module(module_path)
    cls = getattr(mod, cls_name)
    adapter = cls(spec.name, spec.params)
    # carry declared traits from config where the class doesn't override
    if spec.emits_confidence:
        adapter.emits_confidence = True
    return adapter
