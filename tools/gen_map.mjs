// Projects the UK and Ireland outline and every university in
// content/universities.json into SVG coordinates, writing src/map.json.
// Run: node tools/gen_map.mjs   (uses d3-geo, topojson-client, world-atlas)
import { readFileSync, writeFileSync } from "node:fs";
import { geoConicConformal, geoPath } from "d3-geo";
import { feature } from "topojson-client";

const root = new URL("..", import.meta.url).pathname;
const topo = JSON.parse(readFileSync(root + "node_modules/world-atlas/countries-50m.json", "utf8"));
const countries = feature(topo, topo.objects.countries).features;
const uk = countries.find((f) => f.id === "826");
const ie = countries.find((f) => f.id === "372");

const W = 560, H = 800;
const projection = geoConicConformal().parallels([50, 59]).rotate([3.4, 0]).fitExtent([[20, 20], [W - 20, H - 20]], uk);
const path = geoPath(projection);
const round = (d) => d.replace(/(\d+\.\d{1})\d+/g, "$1");

const unis = JSON.parse(readFileSync(root + "content/universities.json", "utf8")).universities.map((u) => {
  const [x, y] = projection([u.lon, u.lat]);
  return { ...u, x: +x.toFixed(1), y: +y.toFixed(1) };
});

writeFileSync(root + "src/map.json", JSON.stringify({ width: W, height: H, uk: round(path(uk)), ie: round(path(ie)), universities: unis }));
console.log("map written:", unis.length, "universities");
