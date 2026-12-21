"""
WhisperX Word-Level Karaoke -> Chibi Lip-Sync JSON Exporter
Usage:
  python work/whisperx_to_lipsync.py input_audio.m4a --output lipsync.json --speaker dugongbooks
  python work/whisperx_to_lipsync.py input_audio.m4a --output lipsync.json --hf-token YOUR_HF_TOKEN  # with multi-speaker diarization
"""
import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser(description="Generate word-level WhisperX JSON for Chibi 3D Lip-Sync Studio")
    parser.add_argument("audio", help="Path to audio file (.mp3, .m4a, .ogg, .wav)")
    parser.add_argument("-o", "--output", default="whisperx_lipsync.json", help="Output JSON path")
    parser.add_argument("--model", default="large-v3", help="WhisperX model name (default: large-v3)")
    parser.add_argument("--lang", default="ko", help="Language code (default: ko)")
    parser.add_argument("--device", default="cuda", help="cuda or cpu (default: cuda)")
    parser.add_argument("--compute-type", default="float16", help="float16 or int8")
    parser.add_argument("--speaker", default="dugongbooks", help="Default speaker id if diarization is off (dugongbooks|minimini|sofa_friend)")
    parser.add_argument("--hf-token", default=None, help="Optional HuggingFace token for pyannote speaker diarization")
    args = parser.parse_args()

    try:
        import whisperx
    except ImportError:
        print("whisperx가 설치되어 있지 않습니다. 다음 명령어로 설치하세요:\n  pip install whisperx", file=sys.stderr)
        sys.exit(1)

    print(f"[1/3] WhisperX 모델 로드 ({args.model}, {args.device})...")
    model = whisperx.load_model(args.model, args.device, compute_type=args.compute_type, language=args.lang)
    audio = whisperx.load_audio(args.audio)
    result = model.transcribe(audio, batch_size=16)

    print("[2/3] 단어 단위(노래방식) 정밀 타임스탬프 정렬 중...")
    model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=args.device)
    aligned = whisperx.align(result["segments"], model_a, metadata, audio, args.device, return_char_alignments=False)

    if args.hf_token:
        print("[2.5/3] 화자 분리(Diarization) 실행 중...")
        diarize_model = whisperx.DiarizationPipeline(use_auth_token=args.hf_token, device=args.device)
        diarize_segments = diarize_model(audio)
        aligned = whisperx.assign_word_speakers(diarize_segments, aligned)

    # Normalize output for chibi_lipsync_engine.js
    out_segments = []
    for seg in aligned.get("segments", []):
        seg_speaker = seg.get("speaker") or args.speaker
        words = []
        for w in seg.get("words", []):
            if "start" not in w or "end" not in w:
                continue
            words.append({
                "word": w.get("word", "").strip(),
                "start": round(float(w["start"]), 3),
                "end": round(float(w["end"]), 3),
                "speaker": w.get("speaker") or seg_speaker,
            })
        if words:
            out_segments.append({
                "speaker": seg_speaker,
                "start": words[0]["start"],
                "end": words[-1]["end"],
                "words": words,
            })

    payload = {"language": args.lang, "segments": out_segments}
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    total_words = sum(len(s["words"]) for s in out_segments)
    print(f"[3/3] 저장 완료: {args.output} ({len(out_segments)}개 문장, {total_words}개 단어)")


if __name__ == "__main__":
    main()
