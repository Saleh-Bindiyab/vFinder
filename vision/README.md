# vFinder — Computer Vision Package
# ===================================
# This directory contains the complete computer vision pipeline.
# It is intentionally isolated from the backend API and database layers.
#
# Package layout:
#
#   preprocessing/   Frame capture and pre-processing (Milestone 2)
#   detection/       YOLO-based vehicle detection (Milestone 3)
#   tracking/        ByteTrack multi-object tracking (Milestone 4)
#   zone_mapping/    Parking zone assignment (Milestone 5)
#   anpr/            Automatic Number Plate Recognition (Milestone 8)
#   pipeline/        End-to-end pipeline orchestration (Milestone 9)
#
# Architectural rules:
#   - detection must be independent from tracking
#   - tracking must be independent from database logic
#   - no import of app.* or backend packages inside vision/
