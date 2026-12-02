// Проверка графов дома настоящим кодом портала: node validate_portal.mjs <graph.js> <file.json> ...
// Печатает JSON {файл: {ok, error?, badLinks?, badNodes?}}.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const [graphJs, ...files] = process.argv.slice(2);
const { validateModel, linkAllowed, NODE_TYPES } = await import(pathToFileURL(graphJs).href);
const out = {};
for (const file of files) {
  const model = JSON.parse(readFileSync(file, 'utf8'));
  const result = validateModel(model);
  if (!result.ok && Array.isArray(model.nodes) && Array.isArray(model.links)) {
    const ids = new Map(model.nodes.map(n => [n.id, n]));
    result.badLinks = model.links.filter(l => !linkAllowed(l.type, ids.get(l.from), ids.get(l.to))).slice(0, 5);
    result.badNodes = model.nodes.filter(n => !NODE_TYPES[n.type] ||
      (NODE_TYPES[n.type].kinds && !NODE_TYPES[n.type].kinds.includes(n.kind))).slice(0, 5);
  }
  out[file] = result;
}
console.log(JSON.stringify(out));
