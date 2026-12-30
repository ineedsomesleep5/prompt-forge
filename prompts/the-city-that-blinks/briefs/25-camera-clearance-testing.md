# Camera clearance testing

[All assignments](README.md) · [Direction and revisions](../feedback.md)

Implement optional low-priority Blender 5.2 Python verification script {{FOLDER}}\qa\clearance.py. Read src/CONTRACT.md and builder-rules. NO rendering whatsoever, no image generation or bakes, no scene modifications, no children. Devise fast, robust optional checker for the lead's eventual .blend to flag frame numbers where the camera touches solid geometry, especially skybridges at -570 and bore re-entry, using evaluated view layer and rays near camera and across center/nearest direction, account for intentional mist/clouds, empty parents, fast motion. Only write checker and docs, no need to wait for artists. Document usage and limits, verify syntax.
