'use strict';

const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { randomBytes } = require('node:crypto');
const path = require('node:path');
const { once } = require('node:events');
const { setTimeout: delay } = require('node:timers/promises');
const { createRequire } = require('node:module');
const { fixtureData } = require('../fixtures/scripts/fixture-data.cjs');

const repo = path.resolve(__dirname, '../..');
const requireBackend = createRequire(path.join(repo, 'backend/package.json'));
const mongoose = requireBackend('mongoose');
const bcrypt = requireBackend('bcrypt');
const models = Object.fromEntries(Object.entries({
  campus: 'campuses', departments: 'departments', students: 'students', admins: 'admins',
  issues: 'issues', feedbacks: 'feedback', notifications: 'notifications',
}).map(([key, model]) => [key, requireBackend(`./models/${model}.model.js`)]));
const mongoOrigin = 'mongodb://127.0.0.1:27188/';
const reference = '2026-12-27T12:15:00.000Z';
const results = [];
const password = randomBytes(24).toString('base64url');
const newPassword = randomBytes(24).toString('base64url');
let failed = 0;

async function fixture(profile) {
  const built = fixtureData(profile, reference);
  const dbName = `dsims_phase2_${profile}_${randomBytes(6).toString('hex')}`;
  const uri = mongoOrigin + dbName + '?directConnection=true';
  const conn = await mongoose.createConnection(uri, { serverSelectionTimeoutMS: 4000 }).asPromise();
  const db = conn.db;
  const hash = await bcrypt.hash(password, 10);
  for (const [key, docs] of Object.entries(built.documents)) {
    assert.equal(models[key].collection.name, key);
    const records = await Promise.all(docs.map(async input => {
      const document = new models[key](input);
      if (key === 'students' || key === 'admins') document.password_hash = hash;
      await document.validate();
      return document.toObject();
    }));
    if (records.length) await db.collection(key).insertMany(records);
  }
  return {
    conn, db, uri,
    id: alias => new mongoose.Types.ObjectId(built.aliases[alias].id),
    actor: alias => {
      const info = built.aliases[alias];
      return built.documents[info.collection].find(doc => doc._id === info.id);
    },
  };
}

async function withServer(data, port, test, backendUrl) {
  const env = {
    ...process.env, PORT: String(port), MONGO_URI: data.uri,
    JWT_SECRET: randomBytes(32).toString('hex'), FRONTEND_URL: 'http://localhost:5173',
    BACKEND_URL: backendUrl ?? '',
  };
  const proc = spawn(process.execPath, ['--require', path.join(repo, 'testing/environment/scripts/bind-backend-loopback.cjs'), 'backend/server.js'], {
    cwd: repo, env, stdio: ['ignore', 'pipe', 'pipe'],
  });
  const exit = once(proc, 'exit');
  let log = '';
  proc.stdout.on('data', chunk => { log += chunk; });
  let startupError = '';
  proc.stderr.on('data', chunk => {
    if (!log.includes('Connected DB:')) startupError += chunk;
  });
  const origin = `http://127.0.0.1:${port}`;
  async function request(method, endpoint, body, token) {
    const headers = {};
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (token) headers.Authorization = `Bearer ${token}`;
    const res = await fetch(origin + endpoint, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(8000),
    });
    const type = res.headers.get('content-type');
    return { status: res.status, body: type?.includes('json') ? await res.json() : await res.text() };
  }
  async function login(alias, loginPassword = password) {
    const response = await request('POST', '/auth/login', { email: data.actor(alias).email, password: loginPassword });
    assert.equal(response.status, 200);
    assert.ok(response.body.token);
    return response.body.token;
  }

  try {
    for (let retry = 0; !log.includes('Connected DB:') && retry < 80; retry++) {
      if (proc.exitCode !== null) throw new Error('Local backend exited during startup. ' + startupError.slice(0, 1800));
      await delay(100);
    }
    assert.ok(log.includes('Connected DB:'), 'Local backend did not connect in time.');
    await test({ request, login, log: () => log });
  } finally {
    if (proc.exitCode === null) proc.kill();
    await exit;
  }
}

async function check(id, title, action) {
  try {
    const result = await action();
    results.push({ id, title, status: 'Pass', observed: result });
  } catch (error) {
    failed++;
    results.push({ id, title, status: 'Fail', observed: error.message });
  }
}
const equalStatus = (res, expected) => {
  assert.equal(res.status, expected);
  return `HTTP ${res.status}`;
};

async function main() {
  const core = await fixture('core');
  const reporting = await fixture('reporting');
  const { db, id, actor } = core;
  const students = db.collection('students');
  const admins = db.collection('admins');
  const feedbacks = db.collection('feedbacks');
  const notifications = db.collection('notifications');
  const reason = 'Synthetic registration review rationale.';
  const noticeCount = () => notifications.countDocuments();
  const assertUnchanged = async (collection, identity, action) => {
    const before = await collection.findOne({ _id: identity });
    const notices = await noticeCount();
    const result = await action();
    assert.deepEqual(await collection.findOne({ _id: identity }), before);
    assert.equal(await noticeCount(), notices);
    return result + ', stored record and notices unchanged';
  };

  try {
    await withServer(reporting, 27200, async ({ request, login }) => {
      const manager = await login('M-A');
      const ownCampus = reporting.actor('M-A').campus_id;
      const otherCampus = reporting.actor('M-B').campus_id;
      await check('TC-27', 'Management report rejects foreign campus filter', async () => {
        const response = await request('GET', '/reports/status-count?campus_id=' + otherCampus, undefined, manager);
        assert.ok(!Array.isArray(response.body), 'Denial must not include report counts.');
        return equalStatus(response, 403);
      });
      await check('TC-23 / regression', 'Management report uses its authorized campus', async () => {
        const scoped = await request('GET', '/reports/status-count?campus_id=' + ownCampus, undefined, manager);
        assert.equal(scoped.status, 200);
        const total = await reporting.db.collection('issues').countDocuments({ campus_id: new mongoose.Types.ObjectId(ownCampus) });
        assert.equal(scoped.body.reduce((sum, row) => sum + row.count, 0), total);
        return `HTTP 200, ${total} own-campus issues`;
      });
    });

    await withServer(core, 27201, async ({ request, login }) => {
      const superAdmin = await login('SA-1');
      const manager = await login('M-A');
      const departmentAdmin = await login('DA-A1');
      const adminInput = { name: 'Synthetic New Admin', email: 'fresh-admin@dsims.invalid', password, role: 'department_admin',
        campus_id: actor('DA-A1').campus_id, department_id: actor('DA-B1').department_id };
      await check('TC-39', 'Administrator creation enforces campus and department pairing', async () => {
        const count = await admins.countDocuments();
        const notices = await noticeCount();
        const response = await request('POST', '/admins', adminInput, superAdmin);
        assert.equal(await admins.countDocuments(), count);
        assert.equal(await noticeCount(), notices);
        return equalStatus(response, 400) + ', no inserted admin or notice';
      });
      await check('TC-36 / regression', 'Administrator creation accepts a matching department', async () => {
        const response = await request('POST', '/admins', { ...adminInput, department_id: actor('DA-A1').department_id }, superAdmin);
        const created = await admins.findOne({ email: adminInput.email });
        assert.equal(String(created?.department_id), actor('DA-A1').department_id);
        return equalStatus(response, 201);
      });
      const review = alias => '/feedback/' + id(alias) + '/review';
      await check('TC-147', 'Review requires escalation', () => assertUnchanged(feedbacks, id('F-NORMAL'), async () =>
        equalStatus(await request('PATCH', review('F-NORMAL'), { super_admin_notes: reason }, superAdmin), 400)));
      await check('TC-144 / regression', 'Authorized escalated review persists', async () => {
        const response = await request('PATCH', review('F-ESC-OPEN'), { super_admin_notes: reason }, superAdmin);
        const reviewed = await feedbacks.findOne({ _id: id('F-ESC-OPEN') });
        assert.equal(reviewed.super_admin_reviewed, true);
        const notice = await notifications.findOne({
          issue_id: reviewed.issue_id, recipient_id: reviewed.admin_id,
          message: 'Super admin has reviewed feedback on one of your handled issues.',
        });
        assert.ok(notice);
        return equalStatus(response, 200);
      });
      for (const [caseId, operation, alias, token, status] of [
        ['TC-153', 'approve', 'S-PENDING-APPROVE', manager, 403],
        ['TC-167', 'reject', 'S-PENDING-REJECT', manager, 403],
        ['TC-286', 'reject', 'S-PENDING-UNVERIFIED', departmentAdmin, 400],
        ['TC-287', 'reject', 'S-A1', departmentAdmin, 400],
      ]) {
        await check(caseId, 'Student decision enforces role and eligibility', () =>
          assertUnchanged(students, id(alias), async () => equalStatus(await request('PATCH', '/admin/' + operation + '/' + id(alias), { reject_reason: reason }, token), status)));
      }
      for (const [operation, alias, status] of [
        ['approve', 'S-PENDING-APPROVE', 'active'],
        ['reject', 'S-PENDING-REJECT', 'suspended'],
      ]) {
        await check('REG-' + operation, 'Scoped decision for a verified pending registration still works', async () => {
          const notices = await noticeCount();
          const response = await request('PATCH', '/admin/' + operation + '/' + id(alias), { reject_reason: reason }, departmentAdmin);
          assert.equal((await students.findOne({ _id: id(alias) })).status, status);
          assert.equal(await noticeCount(), notices + 1);
          return equalStatus(response, 200) + ', expected state and one notice';
        });
      }
    });

    await withServer(core, 27202, async ({ request, log }) => {
      const registration = {
        email: 'test26f989999@namal.edu.pk', student_id: 'CCP-INPUT-UNIQUE', name: 'Synthetic Intake Student',
        password, campus_id: actor('DA-A1').campus_id, department_id: actor('DA-A1').department_id, contact_no: '00000009999',
      };
      for (const [caseId, semester] of [['TC-60', 13], ['TC-98', 1.5]]) {
        await check(caseId, 'Semester input rejected without creating an account', async () => {
          const response = await request('POST', '/auth/register', { ...registration, semester });
          assert.equal(await students.countDocuments({ email: registration.email }), 0);
          return equalStatus(response, 400);
        });
      }
      await check('REG-register / DTD-42', 'Valid integral semester and localhost URL default', async () => {
        const response = await request('POST', '/auth/register', { ...registration, semester: 1 });
        const student = await students.findOne({ email: registration.email });
        assert.equal(student?.semester, 1);
        assert.ok(log().includes('http://localhost:5000/auth/verify/' + student.verification_token));
        return equalStatus(response, 201) + ', local verification URL confirmed';
      });
      await check('REG-verification', 'Verification token changes eligibility only once', async () => {
        const student = await students.findOne({ email: registration.email });
        const link = '/auth/verify/' + student.verification_token;
        equalStatus(await request('GET', link), 200);
        equalStatus(await request('GET', link), 400);
        const current = await students.findOne({ _id: student._id });
        assert.equal(current.is_email_verified, true);
        assert.equal(current.status, 'pending');
        return 'HTTP 200 then HTTP 400, verified status persisted';
      });
    });

    await withServer(core, 27203, async ({ request, log }) => {
      await check('DTD-42', 'Configured verification host normalizes trailing slashes', async () => {
        const email = 'test26f989998@namal.edu.pk';
        const response = await request('POST', '/auth/register', {
          email, student_id: 'CCP-CONFIG-URL', name: 'Synthetic Config Student', password, semester: 12,
          campus_id: actor('DA-A1').campus_id, department_id: actor('DA-A1').department_id, contact_no: '00000009998',
        });
        const student = await students.findOne({ email });
        assert.ok(log().includes('https://backend.dsims.invalid/auth/verify/' + student.verification_token));
        return equalStatus(response, 201) + ', configured URL confirmed without making an external request';
      });
      for (let i = 2; i <= 11; i++) {
        const response = await request('GET', '/auth/verify/' + randomBytes(32).toString('hex'));
        await check(`THROTTLE-${i}`, 'Authentication window limit', () => equalStatus(response, i === 11 ? 429 : 400));
      }
      await check('REG-general-limit', 'Authentication limiter does not block the general health request', async () =>
        equalStatus(await request('GET', '/'), 200));
    }, 'https://backend.dsims.invalid///');

    // Use a fresh rate-limit window and restore the synthetic pending fixture
    // changed by the successful approval regression.
    await students.updateOne({ _id: id('S-PENDING-APPROVE') }, { $set: { status: 'pending' } });
    await withServer(core, 27204, async ({ request }) => {
      for (const [caseId, alias, collection] of [
        ['TC-51', 'S-PENDING-APPROVE', students], ['TC-52', 'DA-INACTIVE', admins],
      ]) {
        await check(caseId, 'Ineligible account cannot start recovery', () => assertUnchanged(collection, id(alias), async () =>
          equalStatus(await request('POST', '/auth/forgot-password', { email: actor(alias).email }), 403)));
      }
      await check('DTD-39', 'One eligible reset token is consumed once', async () => {
        const alias = 'DA-RESET-VALID';
        equalStatus(await request('POST', '/auth/forgot-password', { email: actor(alias).email }), 200);
        const before = await admins.findOne({ _id: id(alias) });
        assert.ok(before.reset_password_token && before.reset_password_expires > new Date());
        const path = '/auth/reset-password/' + before.reset_password_token;
        const results = await Promise.all([newPassword, password].map(new_password => request('PATCH', path, { new_password })));
        assert.deepEqual(results.map(x => x.status).sort(), [200, 400]);
        const after = await admins.findOne({ _id: before._id });
        assert.equal(after.reset_password_token, null);
        assert.equal(after.reset_password_expires, null);
        const winner = results[0].status === 200 ? newPassword : password;
        const other = winner === password ? newPassword : password;
        assert.ok(await bcrypt.compare(winner, after.password_hash));
        const email = actor(alias).email;
        equalStatus(await request('POST', '/auth/login', { email, password: winner }), 200);
        equalStatus(await request('POST', '/auth/login', { email, password: other }), 400);
        return 'One HTTP 200, one HTTP 400. Only the winning password signs in.';
      });
      await check('REG-student-recovery', 'Eligible student can recover and sign in', async () => {
        const alias = 'S-RESET-VALID';
        const email = actor(alias).email;
        equalStatus(await request('POST', '/auth/forgot-password', { email }), 200);
        const account = await students.findOne({ _id: id(alias) });
        assert.ok(account.reset_password_token);
        equalStatus(await request('PATCH', '/auth/reset-password/' + account.reset_password_token, { new_password: newPassword }), 200);
        equalStatus(await request('POST', '/auth/login', { email, password: newPassword }), 200);
        return 'Recovery, reset and sign-in all returned HTTP 200';
      });
    });

    await withServer(core, 27205, async ({ request, login }) => {
      await check('DTD-41 / student', 'Current account state is enforced for student sessions', async () => {
        const token = await login('S-A1');
        equalStatus(await request('GET', '/auth/me', undefined, token), 200);
        await students.updateOne({ _id: id('S-A1') }, { $set: { status: 'suspended' } });
        return equalStatus(await request('GET', '/auth/me', undefined, token), 403);
      });
      await check('DTD-41 / administrator', 'Current account state is enforced for administrator sessions', async () => {
        const token = await login('DA-A2');
        equalStatus(await request('GET', '/auth/me', undefined, token), 200);
        await admins.updateOne({ _id: id('DA-A2') }, { $set: { status: 'inactive' } });
        return equalStatus(await request('GET', '/auth/me', undefined, token), 403);
      });
      await check('DTD-41 / scope', 'Active sessions use the current administrator campus', async () => {
        const token = await login('M-A');
        const changedCampus = actor('M-B').campus_id;
        await admins.updateOne({ _id: id('M-A') }, { $set: { campus_id: new mongoose.Types.ObjectId(changedCampus) } });
        const response = await request('GET', '/reports/status-count?campus_id=' + changedCampus, undefined, token);
        return equalStatus(response, 200);
      });
    });
  } finally {
    await Promise.all([core.conn.close(), reporting.conn.close()]);
  }
}

main().then(() => {
  console.log(JSON.stringify({ reference, transport: 'loopback HTTP and disposable MongoDB', results, failed }, null, 2));
  if (failed) process.exitCode = 1;
}).catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
