// Owner-operated, read-only public student snapshot for registration cases.
const path = require('node:path');
const { createHash } = require('node:crypto');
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
    const rows = await db.collection('students').find({}, {
      projection: { _id: 1, student_id: 1, name: 1, email: 1, campus_id: 1,
        department_id: 1, semester: 1, contact_no: 1, status: 1, is_email_verified: 1,
        verification_token: 1, reset_password_token: 1, reset_password_expires: 1 }
    }).toArray();
    const students = rows.map(({ verification_token, reset_password_token, reset_password_expires, ...publicFields }) => ({
      ...publicFields, verification_token_present: Boolean(verification_token),
      reset_token_fingerprint: reset_password_token ? createHash('sha256').update(reset_password_token).digest('hex') : null,
      reset_expires: reset_password_expires || null
    }));
    process.stdout.write(JSON.stringify({ students }) + '\n');
  } finally {
    await mongoose.disconnect();
  }
}
main().catch(() => { process.stderr.write('Guarded student snapshot failed\n'); process.exitCode = 1; });
