import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
const data = JSON.parse(readFileSync(new URL('./data/portfolio.json', import.meta.url)))
test('resume-backed profile, skills, and education exist', () => {
  assert.equal(data.profile.name, 'Vinod Prajapati')
  assert.ok(data.skills.some(group=>group.items.includes('Python')))
  assert.ok(data.education.length===2)
})
test('all project destinations are preserved', () => {
  assert.deepEqual(data.projects.map(p=>[p.github_url,p.demo_url]), [
    ['https://github.com/Vinod0301/tiffin-food-delivery','https://tiffin-portfolio.onrender.com/'],
    ['https://github.com/Vinod0301/pennywise-expense-tracker','https://pennywise-expense-tracker-sable.vercel.app/']
  ])
})
test('expanded portfolio structure and project details are present', () => {
  assert.equal(data.skills.length, 8)
  assert.equal(data.projects[0].title, 'TiffinConnect')
  assert.equal(data.projects[1].title, 'ExpenseFlow')
  assert.equal(data.projects[0].bullets.length, 10)
  assert.equal(data.projects[1].bullets.length, 11)
  assert.equal(data.projects[1].case_study.length, 4)
  assert.equal(data.profile.roles.length, 8)
  assert.equal(data.profile.availability.length, 3)
  assert.ok(readFileSync(new URL('../public/Vinod-Prajapati-Resume.pdf', import.meta.url)).length > 10000)
})
