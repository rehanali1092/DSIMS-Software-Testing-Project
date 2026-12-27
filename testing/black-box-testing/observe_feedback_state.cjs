// Owner-operated read-only feedback snapshot on the dedicated core fixture.
const path = require('node:path');
const { createRequire } = require('node:module');
const repo = path.resolve(__dirname, '../..');
const backendRequire = createRequire(path.join(repo, 'backend', 'package.json'));
const mongoose = backendRequire('mongoose');
const uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local';

async function main() {
  const [runId, reference] = process.argv.slice(2);
  if (!/^[a-f0-9-]{36}$/.test(runId || '') || !reference || !Number.isFinite(Date.parse(reference))) {
    throw new Error('Invalid fixture identity');
  }
  try {
    await mongoose.connect(uri, { autoCreate: false, autoIndex: false, serverSelectionTimeoutMS: 3000 });
    const db = mongoose.connection.db;
    const cfg = (await db.admin().command({ getCmdLineOpts: 1 })).parsed;
    const hello = await db.admin().command({ hello: 1 });
    const expectedPath = path.join(repo, 'testing', '.local', 'mongo-data');
    if (db.databaseName !== 'dsims_csc422_test' || cfg.net?.port !== 27018 ||
        cfg.net?.bindIp !== '127.0.0.1' || cfg.replication?.replSet !== 'dsims-csc422-local' ||
        !cfg.storage?.dbPath || path.resolve(cfg.storage.dbPath).toLowerCase() !== path.resolve(expectedPath).toLowerCase() ||
        hello.setName !== 'dsims-csc422-local' || !hello.isWritablePrimary ||
        hello.hosts?.length !== 1 || hello.hosts[0] !== '127.0.0.1:27018') {
      throw new Error('Local fixture database guard failed');
    }
    const manifest = await db.collection('ccp_fixture_manifest').findOne({ _id: 'phase-2.1' });
    if (manifest?.run_id !== runId || manifest.profile !== 'core' || manifest.reference !== reference) {
      throw new Error('Active core fixture mismatch');
    }
    const feedback = await db.collection('feedbacks').find({}, {
      projection: { _id: 1, issue_id: 1, student_id: 1, admin_id: 1,
        issue_final_status: 1, rating: 1, was_actually_resolved: 1,
        comment: 1, flag_for_review: 1, requires_super_admin_attention: 1,
        campus_id: 1, department_id: 1, super_admin_reviewed: 1,
        super_admin_reviewed_by: 1, super_admin_notes: 1 }
    }).toArray();
    process.stdout.write(JSON.stringify({ feedback }) + '\n');
  } finally {
    await mongoose.disconnect();
  }
}
main().catch(() => { process.stderr.write('Guarded feedback snapshot failed\n'); process.exitCode = 1; });
