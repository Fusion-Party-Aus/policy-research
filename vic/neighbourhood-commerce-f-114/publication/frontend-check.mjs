/* Run with Node from the patched website checkout. Requires its groq-js dependency. */
import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'

const require = createRequire(resolve('package.json'))
const { parse, evaluate } = require('groq-js')
const related = (id, slug, title = id, _type = 'researchResource') =>
  ({ _id: id, _type, title, slug: slug === null ? undefined : { current: slug } })
const refs = ['valid', 'missing', 'slugless', 'policy', 'untitled', 'invalid']
  .map((_ref) => ({ _type: 'reference', _ref }))
const dataset = [
  { _id: 'f114', _type: 'researchResource', slug: { current: 'f114' }, relatedResearch: refs },
  related('valid', 'valid-slug'),
  related('slugless', null),
  related('policy', 'policy', 'Policy', 'policy'),
  { _id: 'untitled', _type: 'researchResource', slug: { current: 'untitled' } },
  { _id: 'invalid', _type: 'researchResource', slug: { current: 10 }, title: 'Numeric slug' },
]
for (const path of ['src/lib/content-service.ts', 'src/lib/sanity.ts']) {
  const source = readFileSync(path, 'utf8')
  const fields = [...source.matchAll(/"relatedResearch": (.*?)\{\s*\n\s*_id,[\s\S]*?resourceType\s*\n\s*}/g)]
  assert.equal(fields.length, 3, path)
  for (const match of fields) {
    const query = '*[_id=="f114"][0]{' + match[0] + '}'
    const result = await (await evaluate(parse(query), { dataset })).get()
    assert.deepEqual(result.relatedResearch.map(({ _id }) => _id), ['valid'], path)
  }
}
const source = readFileSync('src/pages/research/[slug].astro', 'utf8')
const guard = source.match(/const relatedResearch = ([\s\S]*?)\n\n/)[1]
const filter = new Function('resource', 'return ' + guard)
assert.deepEqual(filter({}), [])
assert.deepEqual(filter({ relatedResearch: [null, related('v', 'valid'), related('invalid', 3), related('blank', ' ')] })
  .map(({ _id }) => _id), ['v'])
assert.match(source, /subjectOf: relatedResearch\.map/)
assert.match(source, /relatedResearch\.length \?/)
assert.match(source, /relatedResearch\.map\(\(related\)/)
console.log('Six projections and the rendering guard passed related-research fixtures')
