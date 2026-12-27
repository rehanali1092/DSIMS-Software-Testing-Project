const fs = require('node:fs');
const path = require('node:path');
const { randomBytes, randomUUID } = require('node:crypto');
const { createRequire } = require('node:module');
const { COLLECTIONS, fixtureData } = require('./fixture-data.cjs');

const repo = path.resolve(__dirname, '../../..');
const privateDir = path.join(repo, 'testing', '.local', 'fixtures');
const target = '127.0.0.1:27018/dsims_csc422_test';
const replicaSet = 'dsims-csc422-local';
const uri = `mongodb://${target}?directConnection=true&replicaSet=${replicaSet}`;
const markerName = 'ccp_fixture_manifest';
const writeActions = new Set(['seed', 'reset', 'clear']);
const cleanupCollections = new Set([...COLLECTIONS, 'tokenblacklists']);

function requireCondition(condition, message) {
  if (!condition) throw new Error(message);
}

function prepareLocalFile(prefix, contents) {
  fs.mkdirSync(privateDir, { recursive: true });
  const output = path.join(privateDir, `${prefix}-${randomUUID()}.json`);
  fs.writeFileSync(output, JSON.stringify(contents, null, 2) + '\n', { mode: 0o600, flag: 'wx' });
  return path.relative(repo, output);
}

async function guard(db) {
  const actual = await db.admin().command({ getCmdLineOpts: 1 });
  const config = actual.parsed;
  const hello = await db.admin().command({ hello: 1 });
  const expectedPath = path.join(repo, 'testing', '.local', 'mongo-data');
  const normalize = (value) => path.resolve(value).toLowerCase();
  requireCondition(
    db.databaseName === 'dsims_csc422_test' &&
    config.net?.port === 27018 && config.net?.bindIp === '127.0.0.1' &&
    config.replication?.replSet === replicaSet &&
    config.storage?.dbPath && normalize(config.storage.dbPath) === normalize(expectedPath) &&
    hello.setName === replicaSet && hello.isWritablePrimary &&
    hello.hosts?.length === 1 && hello.hosts[0] === '127.0.0.1:27018',
    'Live MongoDB target does not match the dedicated Phase 1 instance'
  );
}

function cleanupIds(marker, filename) {
  const selected = Object.fromEntries([...cleanupCollections].map((name) => [name, new Set()]));
  if (marker) {
    for (const value of Object.values(marker.aliases)) selected[value.collection].add(value.id);
  }
  if (filename) {
    requireCondition(marker, 'A cleanup allowlist requires an existing fixture manifest');
    const fullPath = fs.realpathSync(path.resolve(filename));
    const privatePath = fs.realpathSync(privateDir);
    const relative = path.relative(privatePath, fullPath);
    requireCondition(relative && !relative.startsWith('..') && !path.isAbsolute(relative),
      'Cleanup allowlist must be under testing/.local/fixtures');
    const extra = JSON.parse(fs.readFileSync(fullPath, 'utf8'));
    requireCondition(extra.run_id === marker.run_id && extra.records && typeof extra.records === 'object',
      'Cleanup allowlist must name the active fixture run');
    for (const [collection, ids] of Object.entries(extra.records)) {
      requireCondition(cleanupCollections.has(collection) && Array.isArray(ids) &&
        ids.every((id) => typeof id === 'string' && /^[a-f0-9]{24}$/.test(id)),
      'Cleanup allowlist has an unsupported collection or ObjectId');
      for (const id of ids) selected[collection].add(id);
    }
  }
  return selected;
}

async function requireOwnedRecords(db, selected, session) {
  const names = await db.listCollections({}, { nameOnly: true }).toArray();
  for (const { name } of names) {
    if (name === markerName || name === 'ccp_environment_probe' || name.startsWith('system.')) continue;
    const allowed = selected[name] ?? new Set();
    const rows = db.collection(name).find({}, { session, projection: { _id: 1 } });
    for await (const doc of rows) {
      requireCondition(allowed.has(String(doc._id)), `Unowned record in ${name}; operation refused`);
    }
  }
}

async function forStorage(fixture, models, bcrypt) {
  const password = randomBytes(24).toString('base64url');
  const passwordHash = await bcrypt.hash(password, 10);
  const inputs = structuredClone(fixture.documents);
  for (const user of [...inputs.students, ...inputs.admins]) user.password_hash = passwordHash;
  const privateTokens = {};
  if (fixture.profile === 'core') {
    const definitions = require('../data/auth-scenarios.json');
    for (const row of definitions.seeded_tokens) {
      const { collection, id } = fixture.aliases[row.alias];
      const account = inputs[collection].find((item) => item._id === id);
      const value = randomBytes(32).toString('hex');
      const expires = new Date(Date.parse(fixture.reference) + row.expires_offset_ms).toISOString();
      account[row.field] = value;
      account[row.expires_field] = expires;
      privateTokens[row.alias] = { field: row.field, value, expires };
    }
  }
  const records = {};
  for (const name of COLLECTIONS) {
    records[name] = [];
    for (const input of inputs[name]) {
      const document = new models[name](input);
      await document.validate();
      records[name].push(document.toObject());
    }
  }
  return { records, credentials: { password, tokens: privateTokens } };
}

async function verifyBaseline(db, marker, fixture, ObjectId) {
  requireCondition(marker?.profile === fixture.profile && marker.reference === fixture.reference &&
    JSON.stringify(marker.aliases) === JSON.stringify(fixture.aliases), 'Fixture manifest does not match');
  await requireOwnedRecords(db, cleanupIds(marker));
  for (const name of COLLECTIONS) {
    const expected = fixture.documents[name];
    const actual = await db.collection(name).find({ _id: { $in: expected.map((doc) => new ObjectId(doc._id)) } }).toArray();
    requireCondition(actual.length === expected.length, `Unexpected fixture count in ${name}`);
    const byId = new Map(actual.map((row) => [String(row._id), row]));
    for (const input of expected) {
      const row = byId.get(input._id);
      validateFields(input, row, name);
    }
  }
  return fixture.counts;
}

function validateFields(expected, actual, collection) {
  const privateTokenFields = new Set([
    'password_hash', 'verification_token', 'verification_token_expires',
    'reset_password_token', 'reset_password_expires'
  ]);
  function matches(left, right) {
    if (right instanceof Date) return left === right.toISOString();
    if (right?._bsontype === 'ObjectId') return left === String(right);
    if (Array.isArray(left)) {
      return Array.isArray(right) && left.length === right.length &&
        left.every((item, i) => matches(item, right[i]));
    }
    if (left && typeof left === 'object') {
      return right && Object.entries(left).every(([key, value]) => matches(value, right[key]));
    }
    return left === right;
  }
  for (const [key, value] of Object.entries(expected)) {
    if (!privateTokenFields.has(key)) {
      requireCondition(matches(value, actual[key]), `Fixture differs in ${collection}.${key}`);
    }
  }
}

async function main() {
  const [action, profile, reference, approved, allowlist, ...extra] = process.argv.slice(2);
  requireCondition(!extra.length && ['preview', 'generate', 'seed', 'verify', 'reset', 'clear'].includes(action),
    'Use: node manage-fixtures.cjs <action> <profile> <ISO reference> [approved target] [cleanup file]');
  if (writeActions.has(action)) requireCondition(approved === target, `Explicit target confirmation required: ${target}`);
  requireCondition(!allowlist || ['reset', 'clear'].includes(action), 'Cleanup allowlist only applies to reset or clear');

  const fixture = fixtureData(profile, reference);
  const summary = { version: fixture.version, profile, reference: fixture.reference, counts: fixture.counts };
  if (action === 'preview') return console.log(JSON.stringify(summary, null, 2));
  if (action === 'generate') return console.log(prepareLocalFile(`${profile}-preview`, fixture));

  const backendRequire = createRequire(path.join(repo, 'backend', 'package.json'));
  const mongoose = backendRequire('mongoose');
  const ObjectId = mongoose.Types.ObjectId;
  const models = Object.fromEntries(Object.entries({
    campus: 'campuses', departments: 'departments', students: 'students', admins: 'admins',
    issues: 'issues', feedbacks: 'feedback', notifications: 'notifications'
  }).map(([collection, file]) => [collection, backendRequire(`./models/${file}.model.js`)]));
  for (const name of COLLECTIONS) {
    requireCondition(models[name].collection.name === name, `Unexpected Mongoose collection mapping for ${name}`);
  }
  try {
    await mongoose.connect(uri, { autoCreate: false, autoIndex: false, serverSelectionTimeoutMS: 3000 });
    const db = mongoose.connection.db;
    await guard(db);
    const registry = db.collection(markerName);
    const marker = await registry.findOne({ _id: 'phase-2.1' });
    if (action === 'verify') {
      const counts = await verifyBaseline(db, marker, fixture, ObjectId);
      return console.log(JSON.stringify({ ...summary, counts }, null, 2));
    }
    if (action === 'seed') requireCondition(!marker, 'An active fixture already exists; seed refused');
    else requireCondition(marker?.profile === profile && marker.reference === fixture.reference &&
      JSON.stringify(marker.aliases) === JSON.stringify(fixture.aliases),
      'Reset/clear requires the active profile and exact saved reference time');
    const selected = cleanupIds(marker, allowlist);
    await requireOwnedRecords(db, selected);
    const session = await mongoose.startSession();
    try {
      const runId = randomUUID();
      let prepared, credentialFile;
      if (action !== 'clear') {
        prepared = await forStorage(fixture, models, backendRequire('bcrypt'));
        await guard(db);
        for (const name of COLLECTIONS) await models[name].createIndexes();
        credentialFile = prepareLocalFile(`${profile}-credentials`, {
          run_id: runId, ...summary, aliases: fixture.aliases, ...prepared.credentials
        });
      }
      await guard(db);
      await session.withTransaction(async () => {
        const latest = await registry.findOne({ _id: 'phase-2.1' }, { session });
        requireCondition(latest?.run_id === marker?.run_id, 'Fixture manifest changed during operation');
        await requireOwnedRecords(db, selected, session);
        if (marker) {
          for (const [name, ids] of Object.entries(selected).reverse()) {
            if (ids.size) await db.collection(name).deleteMany({ _id: { $in: [...ids].map((id) => new ObjectId(id)) } }, { session });
          }
          await registry.deleteOne({ _id: marker._id, run_id: marker.run_id }, { session });
        }
        if (prepared) {
          for (const name of COLLECTIONS) {
            if (prepared.records[name].length) await db.collection(name).insertMany(prepared.records[name], { session });
          }
          await registry.insertOne({ _id: 'phase-2.1', run_id: runId, ...summary, aliases: fixture.aliases }, { session });
        }
      });
      console.log(JSON.stringify({ action, ...summary, credentialFile }, null, 2));
    } finally {
      await session.endSession();
    }
  } finally {
    await mongoose.disconnect();
  }
}

main().catch((error) => {
  // Database errors may echo document values. Do not print raw driver messages.
  console.error(error.name === 'Error' ? error.message : `Fixture operation failed (${error.name})`);
  process.exitCode = 1;
});
