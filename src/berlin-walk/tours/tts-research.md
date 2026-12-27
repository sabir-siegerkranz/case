# Text-to-speech candidates for the English Berlin walking guide

Research date: 27 December 2026. Research only: nothing was installed and no audio was synthesised. All command lines and scripts below are assembled from the cited documentation and have **not been run**.

The job: English narration, lively conversational female host, 60 to 90 minutes per tour, pre-rendered to files, with German proper names (Gendarmenmarkt, Schloßbrücke, Friedrichswerdersche Kirche, Kupfergraben, Kolonnadenhof, Neue Wache, Bebelplatz, Lustgarten, Schinkel, Stüler) pronounced correctly inside English sentences. Private, non-commercial, audio published on a public web page.

Anything I could not confirm from a primary source is marked **NOT VERIFIED**. The full list is collected in section 9.

---

## 1. Ranked shortlist (test these three first)

| Rank | Candidate | Type | Why |
|---|---|---|---|
| 1 | **Azure Speech, DragonHD voice** (`en-US-Ava:DragonHDLatestNeural`) with SSML | Hosted | It is the only candidate where every control this job needs is documented: word-level `<lang xml:lang="de-DE">`, IPA `<phoneme>`, `<break>`, and no retention of the text; about $2 per tour. |
| 2 | **ElevenLabs Eleven v4** (`eleven_v4`) | Hosted | It is statistically tied for first place in the independent blind-vote arena and is the top-rated model with a documented pronunciation override (inline IPA between slashes), at about $5 to $7 per tour. |
| 3 | **Kokoro-82M v1.0** | Local | It is the only well-rated open model that comfortably fits this Mac (M1, 8 GB), is Apache-2.0 with no limits on publishing output, and accepts a per-word phoneme override, though it has no German voice so the names come out anglicised. |

Next in line if one of these disappoints: **Mistral Voxtral TTS 3 / 3.1** (hosted, $13 per million characters, a per-word IPA dictionary whose inventory includes German sounds) and **Gemini 3.8 Flash TTS** (hosted, free tier, strong natural-language style control, but no documented pronunciation control).

Exact test steps for the three are in section 8.

---

## 2. What I checked on this Mac (read-only)

| Fact | Value | How |
|---|---|---|
| Machine | Apple M1, **8 GB RAM**, arm64 | `sysctl`, `uname -m` |
| OS | macOS 26.5 (Tahoe), build 25F71 | `sw_vers` |
| System Python | 3.9.6 | `python3 --version` |
| Tools present | `ffmpeg`, `brew`, `uv` in `/opt/homebrew/bin` | `which` |
| Tools absent | `espeak-ng` | `which` |
| `say` voices | 184 installed, **none Premium or Enhanced**; English: Samantha, Daniel, Karen, Moira and the Eloquence set (Flo, Sandy, Shelley, ...); German: Anna plus Eloquence | `say -v '?'` |

Two consequences:

- **8 GB RAM rules out the large open models.** Anything in the 3 to 4 billion parameter class (Voxtral 4B open weights, Higgs Audio, Fish Audio) is out of reach, and 0.5B models with 2 to 3 GB weight files are borderline.
- **Python 3.9 is too old for most current packages.** `kokoro` needs Python 3.10 to 3.12, `mlx-audio` needs 3.11+, `pocket-tts` needs 3.10+. Only `piper-tts` still supports 3.9. Because `uv` is installed, `uv venv --python 3.12` solves this without touching the system Python. Sources: PyPI metadata for [kokoro](https://pypi.org/project/kokoro/), [mlx-audio](https://pypi.org/project/mlx-audio/), [pocket-tts](https://pypi.org/project/pocket-tts/), [piper-tts](https://pypi.org/project/piper-tts/).

---

## 3. Independent quality evidence, and its limits

The only broad, current, independent comparison I found is the **Artificial Analysis Speech Arena**, which ranks models by Elo from blind listener preference votes. It is their measurement, not mine. I read the leaderboard on 27 December 2026 (113 models). Source: https://artificialanalysis.ai/text-to-speech/leaderboard

| Candidate (name as listed) | Arena rank | Elo |
|---|---|---|
| Mistral Voxtral 3.1 TTS | 2 | 1348 |
| Eleven v4 Turbo | 4 | 1344 |
| Eleven v4 | 5 | 1342 |
| Gemini 3.8 Flash TTS | 11 | 1288 |
| Gemini 3.8 Flash-Lite TTS | 14 | 1270 |
| Eleven v3 | 25 | 1199 |
| Azure HD 2.5 | 35 | 1158 |
| Multilingual v2 (ElevenLabs) | 59 | 1091 |
| Polly Generative | 70 | 1064 |
| Chirp 3: HD (Google) | 72 | 1062 |
| Kokoro 82M v1.0 | 75 | 1060 |
| Chatterbox (original English model, May 2025) | 93 | 1021 |
| Qwen3 TTS (Alibaba's hosted entry) | 102 | 929 |
| Polly Neural | 106 | 898 |

Ranks 1 to 5 overlap within their confidence intervals (about ±13 to ±17), so the top five are effectively tied.

Limits you should keep in mind:

- The arena scores short clips on general preference. It does **not** test 60-minute consistency, a conversational-host style, or German names in English text. A model ranked 35th with a reliable `<lang>` tag can beat a model ranked 5th for this particular job.
- Piper and Pocket TTS are not on the leaderboard.
- I found **no independent hands-on review** comparing these specific models on long-form narration. A search turned up only vendor blogs and generic listicles. So the long-form verdicts below are either the vendor's own wording or isolated user reports, and are labelled as such.
- The table was extracted from the page by an automated reader; spot-check any figure you intend to rely on.

Two secondary roundups from November 2026, used below where quoted:

- Cekura, "open source TTS" (author Janhvi Nandwani, published 20 Nov 2026): https://www.cekura.ai/blogs/open-source-tts
- andrew.ooo, "Best Open-Source Text-to-Speech Models 2026" (18 Nov 2026; describes itself as "An AI-agent-operated publication, human-supervised", so treat with caution): https://andrew.ooo/answers/best-open-source-text-to-speech-models-2026/

---

## 4. Overview table

Cost per tour assumes 60 to 90 minutes is roughly 60,000 to 90,000 characters (Kokoro's model card estimates 1,000 characters per minute of audio; my extrapolation, not a measured figure for your script).

| Candidate | Where | German names inside English: documented mechanism | Pause control | Cost per tour | May publish audio on a public non-commercial page? |
|---|---|---|---|---|---|
| Azure Speech DragonHD | Hosted | `<lang xml:lang="de-DE">` at word level; `<phoneme>` IPA; `<sub>`; lexicon (alias only on HD) | `<break>` (DragonHD) | about $1.30 to $2.00 | No restriction found; terms not fully read (NOT VERIFIED) |
| ElevenLabs Eleven v4 | Hosted | Inline IPA `/.../`; pronunciation dictionaries; no `<lang>` | No break tags on v4; ellipses and audio tags | about $4.80 to $7.20 | Free plan: non-commercial with attribution. Paid: yes |
| Mistral Voxtral TTS 3 / 3.1 | Hosted | `phoneme_hints` per-word IPA dictionary; "code-mixing" claimed | `[pause]`, `[pause=long]` | about $0.80 to $1.20 | NOT VERIFIED |
| Google Gemini 3.8 Flash TTS | Hosted | None documented; automatic language detection only | Inline `<short pause>` style tags | Free tier, or about $1.60 to $2.40 from 1 Jan 2027 | NOT VERIFIED |
| Google Chirp 3: HD | Hosted | `<phoneme>` and `custom_pronunciations` (IPA); `<lang>` not supported | `<break>` or `[pause]` tags | Free (1M characters per month free), else about $1.80 to $2.70 | NOT VERIFIED |
| Amazon Polly Generative | Hosted | `<lang>` only around **full sentences** on this engine; `<phoneme>` partial | `<break>` | about $1.80 to $2.70 | NOT VERIFIED |
| OpenAI `gpt-4o-mini-tts` | Hosted | None | None documented | n/a | **Excluded: shuts down 6 January 2027** |
| Kokoro-82M | Local | `[word](/phonemes/)` override, English phoneme set only; no German voice | Split text and insert silence yourself | Free | Yes (Apache-2.0) |
| Piper | Local | `[[ espeak phonemes ]]` blocks; separate German voices exist | `--sentence-silence` | Free | Yes with a public-domain or CC0 voice |
| Chatterbox Multilingual V3 | Local | `language_id` per utterance only; German supported | None documented | Free | Yes (MIT), output is watermarked |
| Qwen3-TTS 0.6B / 1.7B | Local | `language` per call or `Auto`; German supported | None documented | Free | Yes (Apache-2.0) |
| Pocket TTS | Local | Separate per-language models; none within a sentence | None documented | Free | Yes with attribution (CC BY 4.0 weights); voice licences vary |
| macOS `say` | Built in | No in-text voice switch | Legacy embedded commands (NOT VERIFIED) | Free | **No: Apple licence forbids public sharing** |

---

## 5. Hosted APIs in detail

### 5.1 Azure Speech (HD voices), Microsoft

- **Name and version.** "Azure Speech in Foundry Tools" text to speech. HD voice families: DragonHD (30+ fine-tuned voices), Dragon HD Omni (700+ voices), Dragon HD Flash. Voice names follow `en-US-Ava:DragonHDLatestNeural`; a pinned version looks like `en-US-Ava:DragonHDV3Neural`. Docs last updated 16 Dec 2026. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices

- **Quality and expressiveness.**
   - Independent: listed as "Azure HD 2.5", rank 35, Elo 1158 in the Artificial Analysis arena. Mid-table, clearly below the top five.
   - Vendor's claim: HD voices "automatically detect emotions in input text, and adjust speaking tone in real-time", and "When given conversational text, the model can reproduce common phonemes like pauses and filler words." Microsoft positions Dragon HD Omni for "audiobooks, podcasts, storytelling". Same page as above.
   - Style control: about 50 style tags such as `[excited]`, `[amused]`, `[curious]`, written inline or as `mstts:express-as`; a `temperature` parameter (0 to 1) trades variety against stability.

- **Foreign words. This is the strongest documentation of any candidate.**
   - `<lang xml:lang>`: documented. "You can adjust the speaking language at both the sentence level and word level." The docs give an example of exactly the voice I recommend speaking `de-DE`. German (`de-DE`, `de-AT`, `de-CH`) is in the supported list. "Non-multilingual voices don't support the `<lang xml:lang>` element by design." https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice
   - Without any tag, "multilingual voices can autodetect the language of the input text". How well autodetection handles a single German noun inside an English sentence is not stated, which is why the explicit tag matters.
   - `<phoneme alphabet="ipa" ph="...">`: documented, also `sapi`, `ups`, `x-sampa`. Caveat from the docs: "Each locale supports a specific phone set" and unrecognised phones return HTTP 400. Whether German phones are accepted inside an `en-US` voice, or need to sit inside a `<lang xml:lang="de-DE">` block, is **NOT VERIFIED**. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-pronunciation
   - Custom lexicon (`<lexicon uri>`, PLS XML, max 100 KB, one locale per file, must be at a reachable URL): documented. On HD voices it "only supports alias", not phonemes.
   - `enhancePronunciation=true` voice parameter for "Proper nouns, names, and uncommon words": documented, but Microsoft says "For deterministic pronunciation control, SSML pronunciation elements remain the recommended approach."
   - **What each voice family supports** (from the HD voices page):

     | SSML element | DragonHD | Dragon HD Omni | Non-HD multilingual (e.g. `en-US-AvaMultilingualNeural`) |
     |---|---|---|---|
     | `<lang xml:lang>` | Yes | Yes | Yes |
     | `<phoneme>` | Yes | **No** | Yes |
     | `<break>` | Yes | **No** | Yes |
     | `<lexicon>` | Alias only | Alias only | Yes |
     | `<prosody>` | No | No | Yes |
     | `<sub>`, `<say-as>`, `<p>`, `<s>` | Yes | Yes | Yes |

     So **DragonHD, not Omni**, is the right family here. The page is internally inconsistent on one point: the table says `mstts:express-as` is not supported on DragonHD, while the style section shows it working on `en-US-Ava:DragonHDV3Neural`. Test it.

- **Price, tier, licence, data.**
   - Price: Neural $15 per 1M characters; **Neural HD $22 per 1M characters** (effective 1 Mar 2026). From Microsoft's public retail price list for West Europe, USD: https://prices.azure.com/api/retail/prices (the human pricing page masks its figures to automated readers: https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/).
   - Free tier (F0): "0.5 million characters free per month" for Neural. No free allowance is listed for HD voices; whether F0 can call HD voices at all is **NOT VERIFIED**.
   - Key and payment: an Azure account, a Speech resource and its key are required. Whether sign-up demands a payment card is **NOT VERIFIED**.
   - Text retention: "Microsoft doesn't retain or store the text that you provide with the real-time synthesis text to speech API", and "Neither input text nor output audio content is stored in Microsoft logs." https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/text-to-speech/data-privacy-security
   - Licence for the audio: I found no clause restricting publication of audio made with prebuilt voices. Microsoft's responsible-use guidance lists "audio books" and "guided museum tours" as appropriate uses and forbids using it "To deceive people". I did not read the full service terms or the code of conduct, so any obligation to disclose that the voice is synthetic is **NOT VERIFIED**. https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/text-to-speech/disclosure-voice-talent

- **Output and pauses.**
   - Sample rates 8, 16, 24, 48 kHz. Formats include `riff-48khz-16bit-mono-pcm` (WAV), `audio-48khz-192kbitrate-mono-mp3`, `ogg-48khz-16bit-mono-opus`. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/rest-text-to-speech
   - Pauses: `<break>` on DragonHD; `<p>` and `<s>` for paragraph and sentence structure. `mstts:silence` is not supported on HD voices.
   - Limits: one REST request returns at most 10 minutes of audio ("it's truncated to 10 minutes"). HD voices are "Real-time only", no batch. Render one request per stop or per paragraph and join with ffmpeg.

### 5.2 ElevenLabs, Eleven v4

- **Name and version.** Eleven v4, model id `eleven_v4`; also `eleven_v4_turbo`, `eleven_v3`, `eleven_multilingual_v2`. https://elevenlabs.io/docs/overview/models

- **Quality and expressiveness.**
   - Independent: Eleven v4 rank 5 (Elo 1342), v4 Turbo rank 4 (1344), tied with the leaders. Eleven v3 is rank 25 (1199) and Multilingual v2 rank 59 (1091).
   - Vendor's claim: v4 is "Perfect for long-form narration with complex emotional delivery"; Multilingual v2 is "Most stable on long-form generations."
   - v4 takes up to 100,000 characters per request (v3: 5,000; Multilingual v2: 10,000), so a whole tour stop fits in one call.
   - Delivery is steered with bracketed audio tags (`[excited]`, `[curious]`, `[whispers]`, or free descriptions like `[Building tension, measured pace]`). https://elevenlabs.io/docs/best-practices/prompting/eleven-v4

- **Foreign words.**
   - SSML `<lang>`: not supported, not mentioned anywhere.
   - Inline IPA: documented for v4. "Unlike older models that require XML-style phoneme tags, Eleven v4 understands IPA symbols when they are wrapped in forward slashes." Vendor's own caveat: it is "more consistent than in previous models, but results can still vary by voice and phrase", and they recommend generating more than once. No list of supported languages or phones is given, so German-specific sounds are **NOT VERIFIED**.
   - SSML `<phoneme>` tags: "only compatible with the `eleven_flash_v2` model", so irrelevant here.
   - Pronunciation dictionaries: documented. `.pls` or TXT upload, alias or phoneme rules, "searches are case sensitive", up to 3 dictionaries per API request via `pronunciation_dictionary_locators`. Whether phoneme rules (as opposed to alias rules) take effect on `eleven_v4` is **NOT VERIFIED**; the docs only say alias rules are the fallback for Multilingual v2. https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices and https://elevenlabs.io/docs/api-reference/text-to-speech/convert
   - Automatic code-switching: only claimed. The models page says v4 can "Maintain consistent voice quality across language switches." Nothing documents behaviour for a single foreign noun. The `language_code` parameter forces one language for the whole request, so it does not help.

- **Price, tier, licence, data.**
   - Price: $0.08 per 1,000 characters for Eleven v4, v3 and Multilingual v2, which is **$80 per 1M characters**; $0.04 per 1,000 for v4 Turbo and Flash. https://elevenlabs.io/pricing/api
   - Plans: Free (10,000 v4 characters a month, API access included, but "Voice Library voices cannot be used through the API on Free"); Starter $6 a month (75,000 v4 characters); Creator $22 a month (275,000). One 90-minute tour may slightly exceed Starter's monthly allowance.
   - API key required; payment needed beyond the free 10,000 characters (about 10 minutes of audio).
   - Licence: "The free plan does not include a commercial license and cannot be used for any commercial purpose", and published free-plan content must credit ElevenLabs. Paid plans include a commercial licence. https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform The exact attribution wording could not be read in full (the summary I obtained says putting "elevenlabs.io" in the title or description satisfies it): **NOT VERIFIED**.
   - Ownership: "you retain all rights in and to your Output". Terms last updated 9 Oct 2026. https://elevenlabs.io/terms-of-use
   - Text retention and training: you grant ElevenLabs a perpetual licence over your content, which may be used to improve models; you "may opt out of our use of your Content for training at any time" in the Data use menu. "Zero retention mode may only be used by enterprise customers." No retention period is stated in the terms.

- **Output and pauses.**
   - Default `mp3_44100_128`. `mp3_44100_192` needs Creator or above; 44.1 kHz PCM and WAV need Pro or above; `opus_48000_*` variants are listed without a tier note.
   - Pauses: "Eleven v4 and Eleven v3 do not support SSML break tags." Use ellipses, punctuation, paragraph structure and audio tags. On older models `<break time="1.5s" />` works up to 3 seconds. Exact sentence-level pause lengths are therefore **not** controllable on v4; the dependable method is to render per paragraph and insert silence with ffmpeg.
   - `seed` exists but "Determinism is not guaranteed."

### 5.3 Mistral Voxtral TTS 3 / 3.1

- **Name and version.** The TTS documentation names "Voxtral TTS 3 (`voxtral-mini-tts-3-0`)". The pricing page also lists "Voxtral Mini TTS 3.1" and the arena lists "Mistral Voxtral 3.1 TTS" (Dec 2026). The model id `voxtral-mini-tts-3-1` is inferred from page links, not shown in the TTS docs I read: **NOT VERIFIED**. https://docs.mistral.ai/studio/audio/text-to-speech and https://docs.mistral.ai/inference/pricing

- **Quality and expressiveness.**
   - Independent: Voxtral 3.1 TTS is rank 2 (Elo 1348); Voxtral 3 TTS is rank 23 (1211). The jump between 3 and 3.1 is large, so make sure you test 3.1.
   - Vendor's documentation: 29 inline emotion tags and 5 pace tags, an expressiveness setting from 1.0 to 4.0. Whole-request style instructions are "not available for offline requests at launch".

- **Foreign words.**
   - `phoneme_hints`: documented. A request-level dictionary mapping a word to a list of IPA phonemes, for example `"phoneme_hints": {"tomato": ["t", "ə", "m", "ɑ", "t", "oʊ"]}`. The API "checks every phoneme of every hint, and rejects the whole request if one of them is invalid." https://docs.mistral.ai/studio/audio/text-to-speech/custom-pronunciation
   - The supported inventory includes the German sounds `x`, `ʏ`, `ø`, `œ`, `ʁ`, `pf`, `ts`, `ɔʏ`, `ɐ`. It does **not** include `ç` (the ich-sound in "Friedrichs", "Kirche"), and "Stress and length marks, such as ˈ or ː, aren't in the list." So stress placement cannot be forced and the ich-sound has to be approximated.
   - A fixed dictionary of ten names sent with every request suits this project well.
   - Code-switching: only claimed. The overview says it "Supports cross-lingual voice cloning and code-mixing" with no detail. https://docs.mistral.ai/capabilities/audio/text_to_speech
   - No SSML.

- **Price, tier, licence, data.**
   - **$13 per million characters** for both 3 and 3.1. https://docs.mistral.ai/inference/pricing
   - No free API tier is listed on that page. API key and billing required.
   - Licence for generated audio, text retention and training use: not stated on the pages I read. **NOT VERIFIED.**
   - Preset English female voices listed in the docs: Sheila (US, `voice_478`), Margaret (US, `voice_447`), Mary (UK, `voice_1787`), Sky (UK, `voice_1786`), Harriet (UK, `voice_590`). https://docs.mistral.ai/studio/audio/text-to-speech/voices

- **Output and pauses.** mp3, wav, pcm, flac, opus. Sample rate not stated for version 3 (the older open-weights release is 24 kHz). Pauses: inline `[pause]` and `[pause=long]`. Maximum input length per request: not stated.

### 5.4 Google: Gemini 3.8 Flash TTS and Chirp 3: HD

**Gemini 3.8 Flash TTS**

- **Name and version.** Model ids `gemini-3.8-flash-tts` and `gemini-3.8-flash-lite-tts`, served through the Gemini API. The Cloud documentation says they "are Generally Available (GA) through the Agent Platform API" and "aren't available through the Cloud Text-to-Speech API." https://aistudio.google.com/docs/speech-generation and https://docs.cloud.google.com/text-to-speech/docs/gemini-tts
- **Quality.** Independent: rank 11 (Elo 1288); Flash-Lite rank 14 (1270). Style is set by a natural-language string (`speech_metadata.style`, e.g. "cheerful and friendly") plus inline tags such as `<laugh>` and `<short pause>`. This is the most direct way of asking for "lively conversational host" among all candidates.
- **Foreign words.** **Nothing documented.** No SSML, no phoneme input, no pronunciation dictionary. "The TTS models detect the input language automatically"; mixing languages inside one request is not addressed. Whether German names come out right is purely empirical.
- **Price, licence, data.** A free tier is available, where content **is** "used to improve our products"; on the paid tier it is not. Paid: $0.50 per 1M text tokens in and $9.00 per 1M audio tokens out through 31 Dec 2026, then $1.00 and $18.00 from 1 Jan 2027. Audio is 25 tokens per second, so one hour of audio is 90,000 tokens, about $1.62 at the January price. Free-tier rate limits are not stated. https://aistudio.google.com/docs/pricing Licence for the audio: **NOT VERIFIED.**
- **Output and pauses.** WAV, 24 kHz mono 16-bit PCM. Pauses through inline tags only; lengths approximate. Maximum input length for 3.8 is not stated (the older Gemini-TTS models on Cloud are capped at 4,000 bytes per field and about 655 seconds of audio).

**Chirp 3: HD** (Cloud Text-to-Speech)

- **Name and version.** Chirp 3: HD voices in Google Cloud Text-to-Speech (no version number given). https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd
- **Quality.** Independent: rank 72 (Elo 1062), level with Kokoro. Not a quality leader any more.
- **Foreign words.** Synchronous requests accept an SSML subset that includes `<phoneme>`, `<sub>`, `<break>`, `<prosody>`, `<say-as>`. `<lang>` is **not** on the list, and "Cloud TTS ignores any elements that aren't on this list." There is also a `custom_pronunciations` field taking IPA or X-SAMPA per phrase, which cannot be combined with SSML input. On the older Neural2 and WaveNet voices `<lang>` is supported only "on a best effort basis". https://docs.cloud.google.com/text-to-speech/docs/ssml
- **Price, licence, data.** $30 per 1M characters with the first 1M characters each month free, so a tour costs nothing. https://cloud.google.com/text-to-speech/pricing "Google does not log any customer Cloud TTS text or audio data." https://docs.cloud.google.com/text-to-speech/docs/data-logging Requires a Google Cloud project with billing enabled.
- **Output and pauses.** LINEAR16, MP3, OGG_OPUS. Pauses by `<break>` or by `[pause short]`, `[pause]`, `[pause long]` in the `markup` field; the model "might occasionally disregard the pause tags". 14 female voices including Aoede, Kore, Leda, Zephyr.

### 5.5 Amazon Polly (Generative engine): not recommended for this job

- `<lang>` is documented, but "For generative voices, the `<lang>` tag can be used only around full sentences." That defeats the purpose for a name in mid-sentence. https://docs.aws.amazon.com/polly/latest/dg/lang-tag.html
- Even where it applies, Polly keeps the base voice's accent: with a US English voice, "pronunciation is based on her native language, US English."
- `<phoneme>` has only "Partial availability" on the generative engine; `<break>` is fully available. https://docs.aws.amazon.com/polly/latest/dg/supportedtags.html
- Independent: Polly Generative rank 70 (Elo 1064).
- $30 per 1M characters (Generative), $16 (Neural); free tier 100,000 generative characters a month for the first 12 months. Output MP3, OGG Vorbis or PCM, default 24 kHz. https://aws.amazon.com/polly/pricing/ and https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html
- Licence for the audio and text retention: **NOT VERIFIED.**

### 5.6 OpenAI: excluded

The Speech API models `gpt-4o-mini-tts`, `tts-1` and `tts-1-hd` are deprecated and "will shut down on January 6, 2027", ten days after this report. The replacement goes through the Realtime API, which is built for live conversation rather than file rendering. The guide documents no SSML, phoneme or pronunciation control. https://developers.openai.com/api/docs/guides/text-to-speech

---

## 6. Local, offline models in detail

None of the local models that fit this Mac documents correct German pronunciation **inside** an English sentence. The realistic local techniques are: (a) a phoneme override on an English voice, which gives anglicised but controlled names; or (b) rendering the German words separately with a German voice and splicing, which gives authentic names but an audible change of speaker. Technique (b) is my suggestion, not something any of these projects documents.

### 6.1 Kokoro-82M

- **Version.** v1.0, released 27 Jan 2025, unchanged since. Python package `kokoro` 0.9.4 (5 Apr 2025). Model card: https://huggingface.co/hexgrad/Kokoro-82M Code: https://github.com/hexgrad/kokoro
- **Quality.**
   - Independent: rank 75 of 113 overall (Elo 1060), about level with Google Chirp 3: HD and Polly Generative, and 10th of 20 open-weights models.
   - andrew.ooo (Nov 2026): "it remains the default for audiobooks, notifications and anything needing high volume at low cost."
   - A user quoted by Cekura: "I use Kokoro TTS to turn text (articles, HN threads) to MP3s to listen to while doing chores, it's been great."
   - The author's own caveats: voices are weak on very short utterances and tend to "rush" on long ones (over about 400 tokens); best results at 100 to 200 tokens per chunk. https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
   - There is no style or emotion control at all, so "lively host" depends entirely on the chosen voice. `af_heart` (grade A) and `af_bella` (grade A-) are the best-graded American female voices.
- **Foreign words.**
   - **No German.** v1.0 covers American and British English, Spanish, French, Hindi, Italian, Japanese, Brazilian Portuguese and Mandarin.
   - Per-word phoneme override: the official README examples use `[Kokoro](/kˈOkəɹO/)`, a Markdown-link form carrying phonemes. It appears in the examples but is not described in prose as a supported feature. https://github.com/hexgrad/kokoro
   - The phonemes must come from Misaki's English set of 49 symbols, which has no German `ç`, `x`, `ʁ`, `ʏ`, `ø`. Misaki's own espeak mapping turns `x` and `ç` into `k`. https://github.com/hexgrad/misaki/blob/main/EN_PHONES.md
   - The model's vocabulary file does contain those extra symbols (for the other languages), but whether an English voice pronounces them sensibly is **NOT VERIFIED**.
   - Net effect: you can fix stress and vowels (so "Gendarmenmarkt" is not mangled), but the result is an English speaker's version of the name, not a German one.
   - No SSML, no lexicon file. A dictionary is easy to emulate by search-and-replace before synthesis.
- **Install and licence.**
   - `pip install "kokoro>=0.9.4" soundfile` in a Python 3.10 to 3.12 environment, plus `espeak-ng`, "used for English OOD fallback". The README gives only apt and Windows instructions; `brew install espeak-ng` is my assumption for macOS (**NOT VERIFIED**).
   - Apple Silicon: "you can explicitly specify the environment variable `PYTORCH_ENABLE_MPS_FALLBACK=1` to enable GPU acceleration."
   - Alternative runtime: `mlx-audio` 0.6.13 with `mlx-community/Kokoro-82M-bf16`. https://github.com/Blaizzy/mlx-audio
   - Size: 82 million parameters, weight file 327 MB.
   - Speed on an M1: not stated in any primary source. **NOT VERIFIED.**
   - Licence: Apache-2.0 for weights and package. Personal non-commercial use and publishing the audio are both fine; no attribution requirement on output.
- **Output.** 24 kHz mono, written as WAV through `soundfile`. `speed` parameter. The pipeline yields one audio chunk per text segment (`split_pattern`), so sentence-level pauses are done by inserting silence between chunks yourself.

### 6.2 Piper

- **Version.** `piper-tts` 1.9.2 (15 Dec 2026), repository `OHF-Voice/piper1-gpl`. The project is "looking for maintainers". https://github.com/OHF-Voice/piper1-gpl
- **Quality.** Not on the arena leaderboard and I found no recent independent listening comparison. It is a small VITS model per voice; expect clear but flat, newsreader-like delivery with no style control. That expectation is my own judgement, **NOT VERIFIED** by a cited comparison.
- **Foreign words.**
   - Raw phoneme injection is documented: "You can inject raw espeak-ng phonemes with `[[ <phonemes> ]]` blocks", for example `I am the [[ bˈætmæn ]]`. Phonemes for a German word can be looked up with `espeak-ng -v de --ipa=3 -q Gendarmenmarkt`. https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md
   - Whether an English voice can render German-only phonemes is **NOT VERIFIED**. The docs note that some voices "skip any phoneme they don't know with a `Missing phoneme from id map` warning."
   - German voices exist (for example `de_DE-kerstin-medium`), so the splice technique is possible.
   - No SSML, no lexicon.
- **Install and licence.**
   - `pip install piper-tts`. Requires Python 3.9 or later and ships a macOS arm64 wheel, so it is the one candidate that runs on the system Python as is. Runs on CPU through onnxruntime.
   - Size: 63 MB for a medium voice, 114 MB for a high one.
   - Speed: described only as "fast"; no figure for Apple Silicon. **NOT VERIFIED.**
   - Engine licence: GPL-3.0-or-later. This governs the program, not the audio it produces.
   - Voice licences: "The Piper project makes no license grant of its own over voice models"; rights follow each voice's training data, listed in its `MODEL_CARD`. Many older voices descend from the Lessac corpus, which is limited to research use. https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md
   - Permissively licensed choices: `en_GB-cori-high` (described on its card as a "UK English female voice", public domain LibriVox recordings, trained from scratch, 22,050 Hz), `en_US-kristin-medium` (public domain), `en_US-kathleen-medium` (CC0); German `de_DE-kerstin-medium` (CC0). I confirmed the speaker's gender only for cori; the others are female by name. Avoid `en_US-hfc_female-medium` (CC BY-NC-SA) and `en_US-amy-medium` (no documented licence). https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md Download a fresh copy: voices were retrained in late 2026 and an old file with the same name may still be Lessac-derived.
- **Output.** 16-bit mono WAV at the voice's rate (22,050 Hz for the voices above). `--sentence-silence <seconds>` adds a fixed pause after every sentence; `length_scale` sets speed. This is the best built-in pause control among the local options.

### 6.3 Chatterbox Multilingual V3 (Resemble AI)

- **Version.** Multilingual V3, 500M parameters, 23 languages including German. The repository opens with: "As of August 2026, Chatterbox is retired research and is no longer maintained." It remains available under MIT with no support. https://github.com/resemble-ai/chatterbox
- **Quality.** The original English Chatterbox (May 2025) is rank 93 (Elo 1021); V3 itself is not listed. The vendor says V3 gives "more natural, conversational speech across languages." It has real expressiveness controls (`exaggeration`, `cfg_weight`) and clones a voice from a short reference clip.
- **Foreign words.** `language_id` is set per `generate()` call, so per utterance. Nothing documents switching inside a sentence or how German names behave under `language_id="en"`. **NOT VERIFIED.** No SSML, phonemes or lexicon.
- **Install and licence.**
   - `pip install chatterbox-tts` (0.1.7, 26 Mar 2026, Python 3.10+, developed on 3.11; pins `torch==2.6.0`). Whether that release already contains V3 or a source install is needed is **NOT VERIFIED**. The README shows `device = "cuda"  # or "cpu" / "mps"`.
   - MLX conversion: `mlx-community/chatterbox-multilingual-v3`, weight file 2.71 GB, used as `mlx_audio.tts.generate --model mlx-community/chatterbox-multilingual-v3 --text "..." --ref_audio reference.wav --lang_code fr`. https://huggingface.co/mlx-community/chatterbox-multilingual-v3
   - Whether 2.71 GB of weights runs acceptably in 8 GB RAM is **NOT VERIFIED**. No speed figure for Apple Silicon.
   - Licence: MIT for code and weights; publishing is allowed. Note: "Every audio file generated by Chatterbox includes Resemble AI's Perth (Perceptual Threshold) Watermarker", an inaudible watermark.
- **Output.** WAV at the model's native rate (`model.sr`; not stated in the README). No pause control.

### 6.4 Qwen3-TTS (Alibaba)

- **Version.** Released 22 Jan 2026; 0.6B and 1.7B variants (Base, CustomVoice, VoiceDesign). https://github.com/QwenLM/Qwen3-TTS
- **Quality.** Cekura's reviewer calls it the open model with "the best mix of license, age, and features", but also quotes a Hugging Face user: "If I break a longer paragraph into sentences, all outputs are significantly different from each other", which is a real risk for a 60-minute narration rendered in chunks. The arena lists Alibaba's hosted "Qwen3 TTS" at rank 102 (Elo 929); how closely that matches the open weights is unclear.
- **Foreign words.** Ten languages including German. `language` is set per call, or `Auto`. Cross-lingual voices are benchmarked; mixed-language text is not discussed. No SSML, phonemes or lexicon. **NOT VERIFIED** for German names in English.
- **Install and licence.**
   - The official README covers CUDA only. On this Mac the route is `mlx-audio` (`mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit`, 1.29 GB; the 1.7B 8-bit build is 2.40 GB).
   - Catch for this project: the nine preset speakers include **no native-English female voice** (the English natives, Ryan and Aiden, are male). A female English host needs either the VoiceDesign model (1.7B only) or voice cloning with the Base model.
   - Licence: Apache-2.0; publishing is fine.
- **Output.** WAV; sample rate returned by the API, not stated in the README. No pause control documented.

### 6.5 Pocket TTS (Kyutai)

- **Version.** `pocket-tts` 4.0.1 (21 Oct 2026). https://github.com/kyutai-labs/pocket-tts
- **Quality.** Not on the arena leaderboard. A user quoted by Cekura says it "randomly outputs something pretty weird sounding mixed in with like 90% good outputs."
- **Foreign words.** It supports English, French, German, Portuguese, Italian, Spanish and Dutch, but as **separate models** chosen with `--language`, so there is no switching inside a sentence. Because any voice can be cloned from a WAV file, the same voice could in principle be used with the English and the German model and the results spliced; that is my idea, untested and **NOT VERIFIED**. No phoneme input documented.
- **Install and licence.**
   - `uvx pocket-tts generate --text "..." --voice alba`, or `pip install pocket-tts` (Python 3.10 to 3.14), or a standalone macOS ARM binary from the releases page.
   - 100M parameters; "Runs on CPU"; "~6x real-time on a CPU of MacBook Air M4" (vendor figure, for an M4, not this M1); "Can handle infinitely long text inputs."
   - Weights: CC BY 4.0 (attribution required). Code licence reported as MIT by Cekura, which I did not confirm in the repository: **NOT VERIFIED**. Voice prompts carry their own licences, listed at https://huggingface.co/kyutai/tts-voices, and some are non-commercial.
- **Output.** WAV. No pause control documented.

### 6.6 Looked at and set aside

- **Voxtral 4B TTS 2603** (Mistral open weights): CC BY-NC 4.0, 4B parameters in BF16, served through vLLM on a GPU. Too large for 8 GB. https://huggingface.co/mistralai/Voxtral-4B-TTS-2603
- **Fish Audio Drama 3**: the top open-weights model in the arena (Elo 1281), but 35B parameters and a custom "Fish Audio Community License". Out of reach locally. https://huggingface.co/fishaudio/drama-3
- **Phonon 40M multilingual** (Gradium) and **Reverb-TTS** (Software Mansion, EN/DE and others): both small, both CC BY-NC 4.0, both runnable through mlx-audio. I could not read the Phonon card (gated) and did not examine Reverb. Worth a look later if Kokoro's anglicised names are not acceptable.
- **XTTS-v2**: weights under the Coqui Public Model License; rank 104. Superseded.

---

## 7. macOS built-in: the `say` command

- **Quality.** Only compact and Eloquence voices are installed on this Mac. Premium and Enhanced voices can be downloaded in System Settings, Accessibility, Spoken Content, and are then usable with `say -v`. https://support.apple.com/en-ca/guide/mac-help/mchlp2290 Several third-party sources state that Siri voices are not available to `say` or to third-party apps; I found no Apple statement, so **NOT VERIFIED**. Even the Premium voices are read-aloud voices with no style control; they are not competitive with the candidates above for a lively host (my judgement).
- **German words mid-sentence.** The manual page offers one `-v voice` per invocation and documents no in-text voice or language switch. Switching to a German voice means rendering each fragment in a separate `say` call and concatenating, which breaks the intonation at every name. Apple's legacy embedded commands (such as `[[slnc 500]]` for a pause or phoneme input mode) may or may not work with current voices: **NOT VERIFIED**. Whether `AVSpeechUtterance(ssmlRepresentation:)` honours `<lang>` is also **NOT VERIFIED**.
- **Output.** AIFF by default; WAVE, CAF and M4A through `--file-format` and `--data-format` (from `man say`).
- **Licence. This is disqualifying.** The macOS Tahoe 26 licence, section 2.F, allows System Voices only "to create your own original content and projects for your personal, non-commercial use", and continues: "No other creation or use of the System Voices ... is permitted by this License, including but not limited to the use, reproduction, display, performance, recording, publishing or redistribution of any of the System Voices ... in a profit, non-profit, public sharing or commercial context." Publishing the audio on a public web page is public sharing. https://www.apple.com/legal/sla/docs/macOSTahoe.pdf

Verdict: useful for a zero-cost timing draft on your own machine; not usable for the published tour.

---

## 8. Minimal test steps for the shortlist

Use the same test paragraph for all three so the results are comparable. Work in a scratch folder outside this project, for example `~/tts-test`. Suggested paragraph (mine):

> Right, here we are on the Gendarmenmarkt, and honestly, it is the prettiest square in Berlin. Two churches, one concert hall, and Schinkel's fingerprints all over it. From here we walk past the Friedrichswerdersche Kirche to Bebelplatz, cross the Schloßbrücke, and end up in the Lustgarten.

Starting-point IPA for the names. These are **my own transcriptions**, not taken from a source; check them against Duden or Wiktionary before relying on them.

| Name | IPA (German) |
|---|---|
| Gendarmenmarkt | ʒanˈdaʁmənˌmaʁkt |
| Schloßbrücke | ˈʃlɔsˌbʁʏkə |
| Friedrichswerdersche Kirche | ˈfʁiːdʁɪçsˌvɛʁdɐʃə ˈkɪʁçə |
| Kupfergraben | ˈkʊpfɐˌɡʁaːbn̩ |
| Kolonnadenhof | kolɔˈnaːdn̩ˌhoːf |
| Neue Wache | ˈnɔʏə ˈvaxə |
| Bebelplatz | ˈbeːbl̩ˌplats |
| Lustgarten | ˈlʊstˌɡaʁtn̩ |
| Schinkel | ˈʃɪŋkl̩ |
| Stüler | ˈʃtyːlɐ |

### 8.1 Azure Speech, DragonHD (hosted)

Nothing to install; `curl` is enough.

1. Create an Azure account and, in the Azure portal, a Speech resource. Choose a region that offers HD voices (check https://learn.microsoft.com/en-us/azure/ai-services/speech-service/regions; West Europe and East US are named for HD Flash voices, and I did not confirm the DragonHD region list: **NOT VERIFIED**). Copy the key from "Keys and Endpoint".
2. In Terminal:

   ```bash
   mkdir -p ~/tts-test && cd ~/tts-test
   export AZURE_SPEECH_KEY='paste-key-here'
   export AZURE_SPEECH_REGION='westeurope'
   ```

3. Save this as `~/tts-test/azure.ssml`:

   ```xml
   <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="en-US">
     <voice name="en-US-Ava:DragonHDLatestNeural">
       Right, here we are on the <lang xml:lang="de-DE">Gendarmenmarkt</lang>, and honestly, it is the prettiest square in Berlin.
       <break time="400ms"/>
       Two churches, one concert hall, and <lang xml:lang="de-DE">Schinkel</lang>'s fingerprints all over it.
       From here we walk past the <lang xml:lang="de-DE">Friedrichswerdersche Kirche</lang> to <lang xml:lang="de-DE">Bebelplatz</lang>,
       cross the <lang xml:lang="de-DE">Schloßbrücke</lang>, and end up in the <lang xml:lang="de-DE">Lustgarten</lang>.
     </voice>
   </speak>
   ```

4. Render:

   ```bash
   curl -sS -X POST "https://${AZURE_SPEECH_REGION}.tts.speech.microsoft.com/cognitiveservices/v1" \
     -H "Ocp-Apim-Subscription-Key: ${AZURE_SPEECH_KEY}" \
     -H "Content-Type: application/ssml+xml" \
     -H "X-Microsoft-OutputFormat: riff-48khz-16bit-mono-pcm" \
     -H "User-Agent: tts-test" \
     --data-binary @azure.ssml -o azure-test.wav
   ```

5. Things to try next, one change at a time:
   - Remove the `<lang>` tags to hear what autodetection alone does.
   - Swap the voice for `en-US-Emma:DragonHDLatestNeural` (exact HD voice list not confirmed, **NOT VERIFIED**) or the non-HD `en-US-AvaMultilingualNeural`, which supports the full SSML set.
   - Add `parameters="temperature=0.8"` on the `<voice>` element, and a style tag such as `[excited]` at the start of a sentence.
   - If a name is still wrong inside `<lang>`, replace it with `<phoneme alphabet="ipa" ph="...">Name</phoneme>` (inside the `<lang>` block if a plain one returns HTTP 400).

   An HTTP 400 means invalid SSML or an unknown phone; 401 means a wrong key or region.

### 8.2 ElevenLabs Eleven v4 (hosted)

Nothing to install.

1. Create an ElevenLabs account (the free plan gives 10,000 v4 characters, enough for this test). Create an API key in the account settings. In the web app pick a female default voice and copy its voice ID (on the free plan, Voice Library voices cannot be used through the API).
2. In Terminal:

   ```bash
   mkdir -p ~/tts-test && cd ~/tts-test
   export ELEVENLABS_API_KEY='paste-key-here'
   export ELEVEN_VOICE_ID='paste-voice-id-here'
   ```

3. Save this as `~/tts-test/eleven.json` (first pass, plain spelling, to hear what the model does unaided):

   ```json
   {
     "model_id": "eleven_v4",
     "text": "[warm, lively] Right, here we are on the Gendarmenmarkt, and honestly, it is the prettiest square in Berlin. Two churches, one concert hall, and Schinkel's fingerprints all over it... From here we walk past the Friedrichswerdersche Kirche to Bebelplatz, cross the Schloßbrücke, and end up in the Lustgarten."
   }
   ```

4. Render:

   ```bash
   curl -sS -X POST "https://api.elevenlabs.io/v1/text-to-speech/${ELEVEN_VOICE_ID}?output_format=mp3_44100_128" \
     -H "xi-api-key: ${ELEVENLABS_API_KEY}" \
     -H "Content-Type: application/json" \
     --data-binary @eleven.json -o eleven-test.mp3
   ```

5. Second pass: for each name that came out wrong, replace it in the text with its IPA between forward slashes, for example `on the /ʒanˈdaʁmənˌmaʁkt/, and honestly`. Generate two or three times; ElevenLabs itself says results "can still vary by voice and phrase."
6. Before any real use: switch off training use under "Data use" in the account, and remember that free-plan audio must carry an ElevenLabs credit when published.

### 8.3 Kokoro-82M (local)

First run needs the network to download about 330 MB of weights from Hugging Face; after that it works offline.

1. Install, in a fresh Python 3.12 environment so the system Python is untouched:

   ```bash
   brew install espeak-ng
   mkdir -p ~/tts-test && cd ~/tts-test
   uv venv --python 3.12 .venv
   source .venv/bin/activate
   uv pip install "kokoro>=0.9.4" soundfile
   ```

2. Save this as `~/tts-test/kokoro_test.py` (adapted from the official README example):

   ```python
   from kokoro import KPipeline
   import soundfile as sf

   pipeline = KPipeline(lang_code='a')  # 'a' = American English, 'b' = British English

   text = '''Right, here we are on the [Gendarmenmarkt](/ʒɑndˈɑɹmənmˌɑɹkt/), and honestly, it is the prettiest square in Berlin.
   Two churches, one concert hall, and [Schinkel](/ʃˈɪŋkᵊl/)'s fingerprints all over it.
   From here we walk past the Friedrichswerdersche Kirche to Bebelplatz, cross the Schloßbrücke, and end up in the Lustgarten.'''

   generator = pipeline(text, voice='af_heart', speed=1, split_pattern=r'\n+')
   for i, (graphemes, phonemes, audio) in enumerate(generator):
       print(i, phonemes)                       # shows what the model was actually asked to say
       sf.write(f'kokoro-{i:03d}.wav', audio, 24000)
   ```

3. Run:

   ```bash
   PYTORCH_ENABLE_MPS_FALLBACK=1 python kokoro_test.py
   ```

   This writes one WAV per line of text (`kokoro-000.wav`, ...).

4. Join the pieces with a 400 ms pause between them:

   ```bash
   ffmpeg -f lavfi -t 0.4 -i anullsrc=r=24000:cl=mono gap.wav
   printf "file 'kokoro-000.wav'\nfile 'gap.wav'\nfile 'kokoro-001.wav'\nfile 'gap.wav'\nfile 'kokoro-002.wav'\n" > list.txt
   ffmpeg -f concat -safe 0 -i list.txt kokoro-test.wav
   ```

5. What to listen for and adjust:
   - The printed phoneme line shows how the unmarked names (Friedrichswerdersche, Bebelplatz, Schloßbrücke, Lustgarten) were guessed. Add a `[Name](/.../)` override for each one that is wrong. The two overrides in the script are my own approximations in Misaki's English symbols (note `ɹ` for r, `ᵊ` for a reduced vowel, the stress mark placed directly before the vowel) and will need tuning by ear.
   - Try `voice='af_bella'`, and `lang_code='b'` with a British voice such as `bf_emma`.
   - Note the time the script takes against the length of the audio; that gives the real speed on this M1, which no source states.

If Kokoro's anglicised names are not good enough, the local fallback is Piper (`pip install piper-tts`; `python3 -m piper_tts.download_voices en_GB-cori-high`; `python3 -m piper_tts -m en_GB-cori-high --sentence-silence 0.4 -f piper-test.wav -- 'text'`), with German names rendered by `de_DE-kerstin-medium` and spliced in.

---

## 9. Points I could not confirm (NOT VERIFIED)

Hosted

1. Azure: whether a German IPA string in `<phoneme>` is accepted under an `en-US` voice, or only inside `<lang xml:lang="de-DE">`.
2. Azure: which regions serve DragonHD voices; the exact list of female DragonHD voices beyond Ava; whether the free F0 tier can call HD voices; whether sign-up needs a payment card.
3. Azure: the licence position on publishing generated audio and any duty to disclose a synthetic voice (service terms and code of conduct not read).
4. Azure: whether `mstts:express-as` works on DragonHD (the vendor page contradicts itself).
5. ElevenLabs: whether inline IPA handles German-specific sounds; whether dictionary phoneme rules take effect on `eleven_v4`; the exact attribution wording required on the free plan; how long text is retained.
6. Mistral: the `voxtral-mini-tts-3-1` model id; licence terms for generated audio; text retention and training use; maximum input length; output sample rate.
7. Google Gemini 3.8 Flash TTS: any pronunciation control; behaviour on mixed-language text; free-tier limits; maximum input length; licence terms for the audio.
8. Amazon Polly and Google Chirp 3: HD: licence terms for publishing the audio; Polly text retention.
9. All hosted candidates: automatic handling of a single German noun in an English sentence is claimed or implied by every vendor and documented in detail by none. Only Azure's explicit `<lang>` tag is documented at word level.

Local

10. Speed of every local model on an M1 with 8 GB. No primary source gives a figure for this hardware.
11. Kokoro: whether English voices can voice the non-English symbols present in the model vocabulary; whether the Homebrew formula `espeak-ng` is the right dependency on macOS; whether the first run needs extra downloads beyond the weights.
12. Piper: whether English voices render German-only phonemes passed in `[[ ]]`; its naturalness relative to Kokoro (my judgement, no cited comparison).
13. Chatterbox Multilingual V3: whether the PyPI release 0.1.7 includes V3; whether it runs in 8 GB; behaviour with German names under `language_id="en"`; output sample rate.
14. Qwen3-TTS: behaviour with German names in English text; whether the 1.7B VoiceDesign build runs in 8 GB.
15. Pocket TTS: code licence (MIT reported second-hand); the cross-model splice idea; licences of individual voice prompts.

macOS

16. That Siri voices are unavailable to `say` (third-party sources only); whether legacy embedded commands and SSML `<lang>` work with current system voices.

General

17. The arena figures in section 3 were read by an automated page reader on 27 Dec 2026 and change as votes arrive.
18. No independent long-form narration test of these specific model versions was found. Quality statements beyond the arena Elo are vendor claims or single user reports, as labelled.
19. The IPA table and the Kokoro phoneme overrides in section 8 are my own and unsourced.
20. Every command and script in section 8 is assembled from documentation and has not been executed.

---

## 10. Source list

Independent and secondary
- Artificial Analysis Speech Arena leaderboard: https://artificialanalysis.ai/text-to-speech/leaderboard
- Cekura open-source TTS review (20 Nov 2026): https://www.cekura.ai/blogs/open-source-tts
- andrew.ooo open-source TTS roundup (18 Nov 2026): https://andrew.ooo/answers/best-open-source-text-to-speech-models-2026/

Azure
- HD voices: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices
- SSML voice and `<lang>`: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice
- SSML pronunciation: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-pronunciation
- REST API and output formats: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/rest-text-to-speech
- Data, privacy and security: https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/text-to-speech/data-privacy-security
- Responsible use: https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/text-to-speech/disclosure-voice-talent
- Pricing page: https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/ and retail price API: https://prices.azure.com/api/retail/prices

ElevenLabs
- Models: https://elevenlabs.io/docs/overview/models
- Eleven v4 prompting: https://elevenlabs.io/docs/best-practices/prompting/eleven-v4
- Best practices (pauses, pronunciation, dictionaries): https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices
- API reference: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- API pricing: https://elevenlabs.io/pricing/api
- Publishing rights: https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform
- Terms of use (9 Oct 2026): https://elevenlabs.io/terms-of-use

Mistral
- TTS overview: https://docs.mistral.ai/studio/audio/text-to-speech and https://docs.mistral.ai/capabilities/audio/text_to_speech
- Custom pronunciation: https://docs.mistral.ai/studio/audio/text-to-speech/custom-pronunciation
- Voices: https://docs.mistral.ai/studio/audio/text-to-speech/voices
- Pricing: https://docs.mistral.ai/inference/pricing

Google
- Gemini API speech generation: https://aistudio.google.com/docs/speech-generation
- Gemini API pricing: https://aistudio.google.com/docs/pricing
- Gemini-TTS on Cloud: https://docs.cloud.google.com/text-to-speech/docs/gemini-tts
- Chirp 3: HD: https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd
- SSML: https://docs.cloud.google.com/text-to-speech/docs/ssml
- Cloud TTS pricing: https://cloud.google.com/text-to-speech/pricing
- Data logging: https://docs.cloud.google.com/text-to-speech/docs/data-logging

Amazon and OpenAI
- Polly supported SSML tags: https://docs.aws.amazon.com/polly/latest/dg/supportedtags.html
- Polly `<lang>`: https://docs.aws.amazon.com/polly/latest/dg/lang-tag.html
- Polly generative voices: https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html
- Polly pricing: https://aws.amazon.com/polly/pricing/
- OpenAI text-to-speech guide: https://developers.openai.com/api/docs/guides/text-to-speech

Local models
- Kokoro model card: https://huggingface.co/hexgrad/Kokoro-82M ; voices: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md ; code: https://github.com/hexgrad/kokoro
- Misaki phoneme set: https://github.com/hexgrad/misaki/blob/main/EN_PHONES.md
- mlx-audio: https://github.com/Blaizzy/mlx-audio
- Piper: https://github.com/OHF-Voice/piper1-gpl ; CLI: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md ; licensing: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md ; permissive voices: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md ; voice files: https://huggingface.co/rhasspy/piper-voices
- Chatterbox: https://github.com/resemble-ai/chatterbox ; MLX build: https://huggingface.co/mlx-community/chatterbox-multilingual-v3
- Qwen3-TTS: https://github.com/QwenLM/Qwen3-TTS ; MLX build: https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit
- Pocket TTS: https://github.com/kyutai-labs/pocket-tts ; voices: https://huggingface.co/kyutai/tts-voices
- Voxtral open weights: https://huggingface.co/mistralai/Voxtral-4B-TTS-2603
- Fish Audio Drama 3: https://huggingface.co/fishaudio/drama-3

Apple
- macOS Tahoe 26 software licence, section 2.F: https://www.apple.com/legal/sla/docs/macOSTahoe.pdf
- Spoken Content voices: https://support.apple.com/en-ca/guide/mac-help/mchlp2290
- `man say` on this Mac
