# Provenance of the videos

The three files in [`videos/`](../videos/) are byte for byte the files that the Internet Archive's Wayback Machine captured from
YouTube. This was checked on 28 November 2026 in two independent ways, and anyone can repeat it:

```bash
python3 tools/check_provenance.py          # about 1-3 minutes, network access to web.archive.org only
```

The record of that run is [`docs/provenance_check_2026-11-28.json`](provenance_check_2026-11-28.json).

## In short

```text
RegicideAnon uploads to YouTube         satellite video: published 19 May 2014    drone video: published 12 June 2014
        |
YouTube encodes renditions              2D (format 22), 19 May 03:46 UTC          2D and stereo formats listed in 2014;
                                        stereo (format 84), 19 May 03:59 UTC,      the archived stream is a 2D re-encode
                                        made from the 2D picture (docs/STEREO.md)  of 21 August 2016 (format 22)
        |
The Wayback Machine captures them       both on 26 May 2014, 5 s apart            on 7 January 2019
        |
videos/ in this repository              satellite_2d.mp4, satellite.mp4           drone.mp4
                                        (same bytes: the archive's digest and a full download agree)
```

The upload itself is not available: YouTube serves only its own encodes. The two satellite files are two encodes of
the same upload, and the stereo one is YouTube's automatic 2D-to-3D conversion of the 2D picture ([`docs/STEREO.md`](STEREO.md)).

## The chain in detail

| | Satellite video, stereo ([`satellite.mp4`](../videos/satellite.mp4)) | Satellite video, 2D ([`satellite_2d.mp4`](../videos/satellite_2d.mp4)) | Drone video ([`drone.mp4`](../videos/drone.mp4)) |
|---|---|---|---|
| YouTube video ID | `5Ok1A1fSzxY` | `5Ok1A1fSzxY` | `ShapuD290K0` |
| Title (archived watch page) | "Satellite Video: Airliner and UFOs" | the same | "UAV-Captures Airliner and UFOs" |
| Channel (archived watch page) | RegicideAnon, channel ID `UCgFXWVfpQYpOw0lRNGsYbbQ` | the same | RegicideAnon, the same channel ID |
| Date on the page | "Published on May 19, 2014" | the same | "Published on Jun 12, 2014" |
| Length on the page | 124 s | 124 s | 137 s |
| First archived watch page | 25 May 2014, 10:09:32 UTC | the same | 27 August 2014, 06:01:21 UTC |
| Archived video stream | captured 26 May 2014, 07:13:34 UTC; YouTube format 84 (720p, stereo side by side) | captured 26 May 2014, 07:13:29 UTC; YouTube format 22 (720p, one view) | captured 7 January 2019, 19:05:46 UTC; YouTube format 22 (720p); stream last modified 21 August 2016 |
| YouTube stream ID in the stream address | `o-ACJ-lxg_lFt5HrozsrUAGYq2557R8jn0ieV2zUXGN_VE` | the same | `o-AKpKQBm9p1-6SZoLTcjHG1EIheUuFyG6EUHSwtiAtxtC` |
| MP4 creation time | 19 May 2014, 03:59:26 UTC | 19 May 2014, 03:46:48 UTC | 21 August 2016, 19:49:45 UTC |
| Archive's digest of the capture (SHA-1, base 32) | `LAAEJSLVPEFVSTGUAKKAY65EPPVWHFMT` | `CQXYYDISBVXJQE46AT5ACWA46PHY2EBH` | `V5F5VI4G56527P45VFZXOJTZGNSX5V2N` |
| SHA-1 of the file in [`videos/`](../videos/) (base 32) | the same | the same | the same |
| Full download of the capture, 28 November 2026 | 12,453,139 bytes, SHA-256 `e6575034...dd54`: the same bytes | 12,517,633 bytes, SHA-256 `02b48752...f494`: the same bytes | 17,297,887 bytes, SHA-256 `f11499cc...d251`: the same bytes |

Full SHA-256 values: [`docs/SOURCES.md`](SOURCES.md).

## The two checks

1. **The archive's own digest.** When the Wayback Machine captures a file, it records a SHA-1 digest of the captured
   bytes in its capture index (CDX). The tool reads that digest for the capture and compares it with the SHA-1 of the
   local file. This check uses a value that the archive wrote in 2014 and 2019, so it does not depend on a download
   made now.
2. **A full download.** The tool downloads the raw capture ("id_" form) and compares its SHA-256 with the local file.

How the tool finds the capture: the archive's YouTube lookup
`https://web.archive.org/web/<time>oe_/http://wayback-fakeurl.archive.org/yt/<video ID>` redirects to the captured
video stream nearest to `<time>`; `2` gives the default. For the satellite video, a time before 26 May 2014 gives the
2D stream, any later time the stereo stream. The redirect gives the capture time and the original stream address, which holds the YouTube format number
(`itag`) and, for the drone, the stream's last-modified time (`lmt`).

The watch pages are checked the same way: the digest of the downloaded page must equal the index digest, then the
title, channel, date and length are read from the page.

## What this does and does not establish

- The files are the YouTube streams of these two video IDs, as YouTube served them to the archive's crawler, on a
  channel named RegicideAnon. YouTube showed the publication dates above.
- **The two satellite files** were captured 7 days after publication, 5 seconds apart, with the same YouTube stream
  ID. Their MP4 headers give creation times on the publication day: 03:46:48 UTC for the 2D rendition and 03:59:26 UTC
  for the stereo (3-D) rendition. YouTube made stereo renditions automatically ([`docs/STEREO.md`](STEREO.md)), so the stereo itself is not evidence
  of how the video was made. The two are separate encodes of one upload: with the 2D picture squeezed 2:1 across,
  frame f of one is frame f of the other (band-passed noise NCC 0.978-0.992), with no shift. The 2D file has twice the
  samples across for the same bit rate.
- **The drone file** is a later YouTube re-encode. The only archived stream was captured in January 2019, and its
  last-modified time is 21 August 2016: YouTube encoded the stream again in 2016. A re-encode cannot add the
  generator's noise; it can only weaken it. The 2014 stream of the drone video is not in the archive's
  lookup (asked for the capture nearest to dates from January 2014 to November 2026: always the 2019 capture).
- The upload itself (the file that RegicideAnon sent to YouTube) is not available. YouTube does not serve it.
- The stereo satellite file in [`videos/`](../videos/) also has the MD5 `bdd90b1099f44373981da5edfa7c1f07`, the hash in the
  names of two attachments on the Metabunk forum (posts of 10 and 14 August 2023 in the main thread), so the same
  bytes circulated in 2023.
