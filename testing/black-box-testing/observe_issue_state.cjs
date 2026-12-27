// Read-only snapshot for the four createIssue black-box cases.
// The owner runs this indirectly through black_box_runner.py against the guarded local fixture.
const path = require('node:path');
const { createRequire } = require('node:module');

const repo = path.resolve(__dirname, '../..');
const expectedPath = path.join(repo, 'testing', '.local', 'mongo-data');
const backendRequire = createRequire(path.join(repo, 'backend', 'package.json'));
const mongoose = backendRequire('mongoose');
const uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local';

async function main() {
  const [runId, reference] = process.argv.slice(2);
  if (!/^[a-f0-9-]{36}$/.test(runId || '') || !reference || !Number.isFinite(Date.parse(reference))) {
    throw new Error('Supply the active fixture run ID and ISO reference');
  }
  try {
    await mongoose.connect(uri, { autoCreate: false, autoIndex: false, serverSelectionTimeoutMS: 3000 });
    const db = mongoose.connection.db;
    const config = (await db.admin().command({ getCmdLineOpts: 1 })).parsed;
    const hello = await db.admin().command({ hello: 1 });
    const normalize = (value) => path.resolve(value).toLowerCase();
    if (db.databaseName !== 'dsims_csc422_test' || config.net?.port !== 27018 ||
        config.net?.bindIp !== '127.0.0.1' || config.replication?.replSet !== 'dsims-csc422-local' ||
        !config.storage?.dbPath || normalize(config.storage.dbPath) !== normalize(expectedPath) ||
        hello.setName !== 'dsims-csc422-local' || !hello.isWritablePrimary ||
        hello.hosts?.length !== 1 || hello.hosts[0] !== '127.0.0.1:27018') {
      throw new Error('Local fixture database guard failed');
    }
    const manifest = await db.collection('ccp_fixture_manifest').findOne({ _id: 'phase-2.1' });
    if (manifest?.run_id !== runId || manifest.profile !== 'core' || manifest.reference !== reference) {
      throw new Error('Active core fixture does not match the private credential file');
    }
    const issues = await db.collection('issues').find({}, {
      projection: { _id: 1, title: 1, description: 1, primary_category: 1, subcategory: 1,
        priority: 1, status: 1, campus_id: 1, student_id: 1, department_id: 1,
        assigned_to_admin_id: 1, is_anonymous: 1, resolution_summary: 1,
        reopen_count: 1, updates: 1, updatedAt: 1 }
    }).toArray();
    const notifications = await db.collection('notifications').find({}, {
      projection: { _id: 1, issue_id: 1, recipient_id: 1, recipient_role: 1, message: 1, is_read: 1 }
    }).toArray();
    process.stdout.write(JSON.stringify({ issues, notifications }) + '\n');
  } finally {
    await mongoose.disconnect();
  }
}

main().catch((error) => {
  // Driver messages may contain data; keep failures generic.
  process.stderr.write(error.message.startsWith('Local fixture') || error.message.startsWith('Active core') ||
    error.message.startsWith('Supply the active') ? error.message + '\n' : 'Fixture snapshot failed\n');
  process.exitCode = 1;
});
