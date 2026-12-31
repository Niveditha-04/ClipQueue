# Video-Organizer-and-Splitter-with-Multithreading

A Flask tool that splits a long video into separate clips using the start and end times in a CSV file, adds a watermark to each clip, and packs the results into a zip for download.

Copyright: Registered with the Copyright Office, New Delhi, India. Reg. No. SW-16203/2023, dated 12/05/2023.
Registered title: Enhanced Tool for Efficient Video Organizer and Splitter with Multithreading

Code

This repository holds the source excerpt filed with the registration, which is the first 10 and last 10 pages of Videosplit.py. The code between the two parts is not included, so the files are for reference and do not run on their own.

File	Contents
videosplit_part1.py	App setup, file listing and deletion, thread class, progress check, CSV reading, start of the split route
videosplit_part2.py	End of the CSV row parser, clip cutting and watermarking, zip download, progress logger
How it works
Reads the video and a CSV with one row per clip.
Takes the start and end time of each row and applies the preroll, postroll and offset.
Cuts the clip with FFmpeg and adds the watermark with MoviePy.
Tracks rendering progress and zips the finished clips.

Supported formats: MP4, MOV, AVI, OGV, WEBM
