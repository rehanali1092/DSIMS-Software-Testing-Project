const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const DAY = 86_400_000;
const PROFILE = { core: 1, reporting: 2, performance: 3 };
const FILES = {
  campus: 'campuses', departments: 'departments', students: 'students',
  admins: 'administrators', issues: 'complaints', feedbacks: 'feedback', notifications: 'notifications'
};
const COLLECTIONS = Object.keys(FILES);
const REFERENCES = new Set([
  'campus_id', 'department_id', 'student_id', 'assigned_to_admin_id', 'issue_id',
  'admin_id', 'recipient_id', 'updated_by', 'super_admin_reviewed_by'
]);
const read = (file) => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));

function performanceIssues(students, admins) {
  const spec = read('performance/distribution.json');
  return spec.groups.flatMap((group) => {
    const owner = students.find((student) => student.alias === group.student_id);
    const admin = admins.find((item) => item.role === 'department_admin' &&
      item.status === 'active' && item.department_id === owner.department_id);
    return Array.from({ length: group.count }, (_, index) => {
      const status = spec.status_cycle[index % spec.status_cycle.length];
      const alias = `P-${owner.alias}-${String(index + 1).padStart(4, '0')}`;
      const resolved = status === 'resolved' || status === 'closed';
      const summary = 'Synthetic service restored and verified with a second check.';
      const submittedAt = -10 * DAY + index * 60_000;
      const updates = [];
      const add = (actor, role, from, to, message) => {
        updates.push({
          timestamp: `T${submittedAt + updates.length * 1000}ms`,
          updated_by: actor, updater_role: role, old_status: from, new_status: to, message
        });
      };
      add(owner.alias, 'student', null, 'submitted', 'Synthetic performance complaint submitted.');
      if (status !== 'submitted') {
        add(admin.alias, 'department_admin', 'submitted', 'under_review', 'Synthetic case assigned.');
      }
      if (status === 'in_progress' || resolved) {
        add(admin.alias, 'department_admin', 'under_review', 'in_progress', 'Synthetic work started.');
      }
      if (resolved) add(admin.alias, 'department_admin', 'in_progress', 'resolved', summary);
      if (status === 'closed') add(admin.alias, 'department_admin', 'resolved', 'closed', 'Synthetic case closed.');
      if (status === 'rejected') {
        add(admin.alias, 'department_admin', 'under_review', 'rejected',
          'Synthetic request does not meet the submission criteria.');
      }
      return {
        alias, title: `Synthetic performance complaint ${alias}`,
        description: 'Synthetic Wi-Fi service interruption for controlled local workload measurements.',
        primary_category: 'internet', subcategory: 'wifi', priority: 'medium', status,
        campus_id: owner.campus_id, department_id: owner.department_id, student_id: owner.alias,
        assigned_to_admin_id: status === 'submitted' ? null : admin.alias,
        attachments: [], updates, is_anonymous: false, resolution_summary: resolved ? summary : null,
        createdAt: updates[0].timestamp, updatedAt: updates.at(-1).timestamp
      };
    });
  });
}

function fixtureData(profile, reference) {
  if (!Object.hasOwn(PROFILE, profile)) throw new Error('Choose core, reporting or performance');
  if (!/T.*(?:Z|[+-]\d{2}:\d{2})$/.test(reference) || !Number.isFinite(Date.parse(reference))) {
    throw new Error('Supply an ISO-8601 reference time with an explicit timezone');
  }
  const anchor = new Date(reference).toISOString();
  const data = Object.fromEntries(COLLECTIONS.map((key) => [key, read(`data/${FILES[key]}.json`)]));
  if (profile !== 'core') {
    data.issues = profile === 'reporting'
      ? read('reporting/complaints.json') : performanceIssues(data.students, data.admins);
    data.feedbacks = [];
    data.notifications = [];
  }
  const aliases = {};
  for (const [i, name] of COLLECTIONS.entries()) {
    for (const [j, record] of data[name].entries()) {
      if (Object.hasOwn(aliases, record.alias)) throw new Error(`Duplicate alias ${record.alias}`);
      const hex = (n, width) => n.toString(16).padStart(width, '0');
      aliases[record.alias] = { collection: name, id: `a5d5${hex(PROFILE[profile], 2)}${hex(i + 1, 2)}${hex(j + 1, 16)}` };
    }
  }
  function materialize(record, collection) {
    const output = {};
    for (const [key, value] of Object.entries(record)) {
      if (key === 'alias') {
        output._id = aliases[value].id;
      } else if (REFERENCES.has(key) && value !== null && !(key === 'student_id' && collection === 'students')) {
        if (!Object.hasOwn(aliases, value)) throw new Error(`Unknown reference ${value} for ${key}`);
        output[key] = aliases[value].id;
      } else if (Array.isArray(value)) {
        output[key] = value.map((item) => typeof item === 'object' && item !== null ? materialize(item, null) : item);
      } else if (typeof value === 'string' && /^T(?:[+-]\d+ms)?$/.test(value)) {
        const delta = value === 'T' ? 0 : Number(value.slice(1, -2));
        output[key] = new Date(Date.parse(anchor) + delta).toISOString();
      } else {
        output[key] = value;
      }
    }
    return output;
  }
  const documents = Object.fromEntries(COLLECTIONS.map((key) => [key, data[key].map((item) => materialize(item, key))]));
  const counts = Object.fromEntries(COLLECTIONS.map((key) => [key, documents[key].length]));
  return { version: 1, profile, reference: anchor, aliases, counts, documents };
}

module.exports = { COLLECTIONS, fixtureData };
