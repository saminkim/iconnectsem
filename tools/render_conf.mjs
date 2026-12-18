// Prints the conference page fragments for content/conference.json as JSON (used by src/build.py).
import { readFileSync } from "node:fs";
import { renderConference, normalizeConference } from "../lib/conference.js";
const data = normalizeConference(JSON.parse(readFileSync(new URL("../content/conference.json", import.meta.url))));
process.stdout.write(JSON.stringify(renderConference(data)));
