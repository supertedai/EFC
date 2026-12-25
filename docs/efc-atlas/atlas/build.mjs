// Builds <outDir>/SYSTEM.md and <outDir>/atlas.html from data.mjs (same folder).
// Usage: bun <atlasDir>/build.mjs   — outDir = parent of atlasDir by default, or META.outDir
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { META, DECISIONS, GROUPS, NODES, RELATIONS, FLOWS, CH, HOW_HTML } from './data.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = META.outDir ? join(here, META.outDir) : join(here, '..');

// ---------- shared helpers ----------
const Q = (c) => (typeof c === 'string' ? { q: c } : c);
const md = (s) =>
  String(s)
    .replace(/<code>(.*?)<\/code>/g, '`$1`')
    .replace(/<mark>(.*?)<\/mark>/g, '**$1**')
    .replace(/<em>(.*?)<\/em>/g, '_$1_')
    .replace(/<b>(.*?)<\/b>/g, '**$1**')
    .replace(/<\/p>\s*<p>/g, '\n\n')
    .replace(/<[^>]+>/g, '')
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .trim();
const groupTitle = Object.fromEntries(GROUPS.map((g) => [g.id, g.title]));
const checkNotice = 'Checks run separately. This description reports no result and adds no evidence.';
const cnt = { open: 0, res: 0, routed: 0 };
NODES.forEach((n) => (n.cond || []).map(Q).forEach((c) => (c.r ? cnt.res++ : c.to ? cnt.routed++ : cnt.open++)));

// ---------- SYSTEM.md ----------
function buildSystemMd() {
  const out = [];
  out.push(`# ${META.title} — System Definition`, '');
  out.push(META.intro, '');
  const pending = RELATIONS.filter(r => r.calculation?.unresolved);
  out.push(`_Node questions · **${cnt.open} open · ${cnt.routed} routed · ${cnt.res} resolved**. Unresolved calculations · **${pending.length}**._`, '');
  out.push('## One paragraph', '', META.onePara, '');
  out.push('## Decisions locked', '', '| Axis | Decision | ADR |', '|---|---|---|');
  DECISIONS.forEach((d) => out.push(`| ${d.axis} | ${d.decision} | ${d.adr} |`));
  out.push('');
  out.push('## Cost model', '');
  META.costModel.forEach((l) => out.push(l));
  if (META.deepDive) out.push('## Deep dives', '', META.deepDive, '');
  out.push('## Reading order (the atlas chapters)', '');
  CH.forEach((c, i) => out.push(`${i + 1}. **${c.title}** — ${md(c.lede)}${c.reveal.length ? ` _(adds ${c.reveal.join(', ')})_` : ''}`));
  out.push('');
  out.push('## Structures', '');
  const index = [];
  for (const g of GROUPS) {
    out.push(`### ${g.title}${g.id === 'off' ? ' (designed for, not built)' : ''}`, '');
    for (const n of NODES.filter((n) => n.group === g.id)) {
      out.push(`#### ${n.code} · ${n.name}${n.ghost ? ' _(no group yet)_' : ''}`, '');
      if (n.engineCheck?.blocked) {
        if (!n.engineCaution) throw new Error(`Missing unit restriction for ${n.name}`);
        out.push(`> **Unit restriction** · ${n.engineCaution}`, '');
      } else if (n.engineCaution) {
        out.push(`**Engine limitation.** ${n.engineCaution}`, '');
      }
      if (n.engineCheck) {
        const scope = n.engineCheck;
        out.push(`**Software check scope** · ${scope.observable} (${scope.unit})`, '',
          checkNotice, '', scope.limits, '', scope.regime, '', scope.check, '',
          `Source \`${scope.source}\``, '');
      }
      out.push(`**In one line.** ${md(n.one)}`, '');
      out.push(`**What it does.** ${md(n.what)}`, '');
      out.push(`**How it's built.** ${md(n.how)}`, '');
      if (n.steps) {
        out.push('**Steps in execution.**', '');
        n.steps.forEach((s, i) => out.push(`${i + 1}. **${s[0]}** — ${s[1]}`));
        out.push('');
      }
      const cs = (n.cond || []).map(Q);
      if (cs.length) {
        out.push('**Questions.**', '');
        cs.forEach((c, i) => {
          const id = `Q-${n.code}${i + 1}`;
          out.push(c.r ? `- ~~**${id}** ${md(c.q)}~~ ✓ ${md(c.r)}` : c.to ? `- **${id}** ${md(c.q)} → _${md(c.to)}_` : `- **${id}** ${md(c.q)}`);
          index.push([id, n.code, c]);
        });
        out.push('');
      }
    }
  }
  out.push('## Declared relations', '',
    'Use these links for navigation. ANALOGOUS_TO is symmetric. All other arrows follow the stored direction.', '',
    'Only COMPUTED_BY identifies a physical calculation with a defined scope. Evidence stays with the node that declares it under epistemics.', '',
    '| Subject | Relation | Object |', '|---|---|---|');
  for (const r of RELATIONS) {
    out.push(`| \`${r.subject}\` | \`${r.predicate}\` | \`${r.object}\` |`);
  }
  out.push('');
  for (const {subject, object, calculation: c} of RELATIONS) {
    if (!c) continue;
    out.push(`### Physical calculation · ${subject} → ${object}`, '', `**${c.observable}** (${c.unit})`, '',
      c.regime, '', c.limits, '', `Source \`${c.source}\``, '', c.check, '');
    const s = c.sensitivity, u = c.unresolved;
    if (s) out.push(`Local derivative of \`${s.output}\` with respect to \`${s.input}\` is \`${s.derivative}\` (${s.unit}). ${s.assumptions}`, '', `Source \`${s.source}\``, '');
    if (u) out.push(`**${u.hypothesis}** — ${u.parameters.join(', ')} remain ${u.status}. ${u.reason}`, '');
  }
  out.push('## Flows (representative packets)', '', 'Payload shapes are what the design implies, not measured traffic.', '');
  for (const f of FLOWS) {
    out.push(`### ${f.name}`, '', '| # | From → To | Packet | Representative payload |', '|---|---|---|---|');
    f.hops.forEach((h, i) => out.push(`| ${i + 1} | ${h[0]} → ${h[1]} | ${h[2]} | \`${JSON.stringify(h[3]).replace(/\|/g, '\\|')}\` |`));
    out.push('');
  }
  if (pending.length) {
    out.push('## Unresolved calculations', '');
    for (const { subject, object, calculation: { unresolved: u } } of pending) {
      out.push(`- ${subject} → ${object} · ${u.hypothesis} · ${u.parameters.join(', ')} ${u.status}`);
    }
    out.push('');
  }
  out.push('## Questions — index', '', 'Node questions by ID. ✓ resolved · → routed · otherwise open.', '');
  index.forEach(([id, code, c]) => out.push(c.r ? `- ~~**${id}**~~ (${code}) ✓ ${md(c.r)}` : `- **${id}** (${code}) ${md(c.q)}${c.to ? ' → ' + md(c.to) : ''}`));
  out.push('');
  // The atlas's own holes, next to the questions it already declares. Carried
  // as data (META.busHull) so the generator owns the numbers and this file owns
  // only the heading — a section that counted anything here would be a second
  // counter of one thing.
  if (META.busHull && META.busHull.length) {
    out.push('## Known holes', '');
    META.busHull.forEach((p) => out.push(p, ''));
  }
  if (META.platformGives || META.weOwn) out.push('## What the platform gives vs what we own', '', `**Platform gives:** ${META.platformGives||''}`, '', `**We own:** ${META.weOwn||''}`, '');
  if (META.filesystem) out.push('## Planned filesystem', '', '```', META.filesystem.trimEnd(), '```', '');
  out.push('## How this file is maintained', '', `Generated from \`${META.sourcePath||'atlas/data.mjs'}\` by \`${META.buildCmd||'bun atlas/build.mjs'}\`, which also builds the interactive atlas (\`atlas.html\`${META.artifactUrl?`, published at ${META.artifactUrl}`:''}). Edit the data file, rebuild, republish — never edit this file by hand.`, '');
  return out.join('\n');
}

// ---------- atlas.html ----------
function buildAtlasHtml() {
  const tpl = readFileSync(join(here, 'template.html'), 'utf8');
  const decisionsHtml = DECISIONS.map((d) => `<li><b>${d.axis}.</b> ${md(d.decision).replace(/\*\*(.*?)\*\*/g, '<b>$1</b>').replace(/`(.*?)`/g, '<code>$1</code>').replace(/\[(.*?)\]\((.*?)\)/g, '$1')}</li>`).join('');
  const data = [
    `const CHECK_NOTICE = ${JSON.stringify(checkNotice)};`,
    `const GROUPS = ${JSON.stringify(GROUPS)};`,
    `const NODES = ${JSON.stringify(NODES).replace(/</g, '\\u003c')};`,
    `const RELATIONS = ${JSON.stringify(RELATIONS).replace(/</g, '\\u003c')};`,
    `const FLOWS = ${JSON.stringify(FLOWS)};`,
    `const CH = ${JSON.stringify(CH)};`,
    `const HOW_HTML = ${JSON.stringify(HOW_HTML)};`,
    `const DECISIONS_HTML = ${JSON.stringify(decisionsHtml)};`,
  ].join('\n');
  return tpl.replace('__TITLE__', META.title + ' Atlas').replace('/*__DATA__*/', () => data + `\nconst STATS = ${JSON.stringify(META.stats||[])};\nconst TITLE = ${JSON.stringify(META.title||'System')};`);
}

writeFileSync(join(outDir, 'SYSTEM.md'), buildSystemMd());
writeFileSync(join(outDir, 'atlas.html'), buildAtlasHtml());
console.log(`built SYSTEM.md + atlas.html · ${cnt.open} open · ${cnt.res} resolved · ${NODES.length} structures · ${DECISIONS.length} decisions`);
