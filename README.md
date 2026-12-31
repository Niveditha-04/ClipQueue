# Video Organizer and Splitter with Multithreading

> Registered software | Copyright Office, New Delhi | Reg. No. SW-16203/2023

![Python](https://img.shields.io/badge/Python-3-blue.svg)
![Flask](https://img.shields.io/badge/Flask-web%20app-black.svg)
![MoviePy](https://img.shields.io/badge/MoviePy-1.x-orange.svg)
![FFmpeg](https://img.shields.io/badge/FFmpeg-video-green.svg)

A Flask web app that turns one long recording into separate, watermarked clips. It reads the start and end times from a CSV file, cuts each clip, and packs the finished clips into a zip for download.

## Features

- **CSV driven splitting:** one row in the CSV makes one clip
- **Clip names from the data:** built from the order and queue numbers
- **Time adjustments:** preroll, postroll, and a positive or negative offset
- **Watermarking:** adds a logo to every clip
- **Multithreading:** a thread class with callbacks for background work
- **Progress tracking:** reports the rendering percentage
- **Zip download:** all selected clips in one file

## How it works

```mermaid
flowchart LR
    A[Video + CSV] --> B[Read clip times]
    B --> C[Apply preroll, postroll and offset]
    C --> D[Cut with FFmpeg]
    D --> E[Add watermark with MoviePy]
    E --> F[Download zip]
```

## Input

**Video:** MP4, MOV, AVI, OGV or WEBM

**CSV:** one row per clip, with times as `HH:MM:SS`

| Order Number | Queue Number | Started (Elapsed) | Ended (Elapsed) |
|---|---|---|---|
| 1042 | 1 | 00:05:10 | 00:07:45 |
| 1043 | 2 | 00:07:50 | 00:11:20 |

## Routes

| Route | Purpose |
|---|---|
| `/Home` | Main page |
| `/getFiles` | List saved projects |
| `/readFiles` | Return file contents |
| `/getSplitData` | Read the clip list from the CSV |
| `/splitFiles` | Cut and watermark a clip |
| `/checkFile` | Check whether a clip is ready, with progress |
| `/zipFiles` | Pack clips into a zip |
| `/downloadZip` | Download the zip |
| `/deleteFile` | Delete a project and its clips |

## Repository structure

```
├── videosplit_part1.py    # App setup, file routes, CSV reading, start of the split route
├── videosplit_part2.py    # Cutting, watermarking, zip download, progress logger
├── requirements.txt
└── README.md
```

> [!NOTE]
> This repository contains the source excerpt filed with the copyright registration: the first 10 and last 10 pages of `Videosplit.py`. It is shared for reference and does not run on its own.

## Built with

Python, Flask, MoviePy, FFmpeg, Pillow, python-magic, Proglog

## Copyright

**Title:** Enhanced Tool for Efficient Video Organizer and Splitter with Multithreading<br>
**Registration:** SW-16203/2023, dated 12 May 2023<br>
**Authority:** Copyright Office, New Delhi, India

All rights reserved. Please ask for permission before reusing this code.
