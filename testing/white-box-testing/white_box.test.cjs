/** Approved-oracle assertions for the two selected handlers. Importing this file
 * is a Jest operation; the project owner will decide when to run Jest.
 * The 60 checked-in vectors are mocked; no MongoDB or HTTP call is made here.
 */
const fs = require('node:fs');
const path = require('node:path');

jest.mock('../../backend/models/issues.model', () => ({ findById: jest.fn() }));
jest.mock('../../backend/models/notifications.model', () => ({ create: jest.fn() }));
jest.mock('../../backend/models/feedback.model', () => ({ findOne: jest.fn(), create: jest.fn() }));

const Issue = require('../../backend/models/issues.model');
const Notification = require('../../backend/models/notifications.model');
const Feedback = require('../../backend/models/feedback.model');
const { updateIssueStatus } = require('../../backend/controllers/issues.controller');
const { submitFeedback } = require('../../backend/controllers/feedback.controller');

const fixture = (name) => JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'fixtures', 'white-box-fixtures', name), 'utf8'));
const statusFixture = fixture('update-issue-status.json');
const feedbackFixture = fixture('submit-feedback.json');
const clone = (value) => structuredClone(value);

function expand(value) {
  if (value && typeof value === 'object' && !Array.isArray(value)) {
    if (Object.keys(value).length === 2 && typeof value.repeat === 'string' && Number.isInteger(value.count)) {
      return value.repeat.repeat(value.count);
    }
    return Object.fromEntries(Object.entries(value).map(([key, entry]) => [key, expand(entry)]));
  }
  return Array.isArray(value) ? value.map(expand) : value;
}

function makeState(definition, vector) {
  const state = expand(clone(definition.defaults));
  const roots = ['Issue.findById', 'Feedback.findOne', 'Feedback.create', 'Notification.create', 'issue.save', 'params', 'body', 'user', 'clock'];
  for (const [key, raw] of Object.entries(vector.overrides || {})) {
    if (key === 'omit') continue;
    const root = roots.find((prefix) => key === prefix || key.startsWith(prefix + '.'));
    if (!root) throw new Error(`Unknown fixture override ${key}`);
    if (key === root) {
      state[root] = expand(clone(raw));
    } else {
      const fields = key.slice(root.length + 1).split('.');
      let target = state[root];
      for (const field of fields.slice(0, -1)) target = target[field];
      target[fields.at(-1)] = expand(clone(raw));
    }
  }
  for (const key of [...(vector.omit || []), ...(vector.overrides?.omit || [])]) {
    const [root, ...fields] = key.split('.');
    let target = state[root];
    for (const field of fields.slice(0, -1)) target = target[field];
    delete target[fields.at(-1)];
  }
  return state;
}

function rejecting(value) {
  if (value && typeof value === 'object' && Object.hasOwn(value, 'reject')) {
    const payload = value.reject;
    const error = new Error(typeof payload === 'string' ? payload : 'fixture error');
    if (payload && typeof payload === 'object' && payload.code) error.code = payload.code;
    return Promise.reject(error);
  }
  return Promise.resolve(value);
}

function response() {
  const res = { statusCode: 200, body: undefined };
  res.status = jest.fn((code) => { res.statusCode = code; return res; });
  res.json = jest.fn((body) => { res.body = body; return res; });
  return res;
}

function prepare(definition, vector) {
  const state = makeState(definition, vector);
  const issue = state['Issue.findById'] && !state['Issue.findById'].reject ? state['Issue.findById'] : null;
  if (issue) issue.save = jest.fn(() => rejecting(state['issue.save']));
  Issue.findById.mockImplementation(() => rejecting(issue || state['Issue.findById']));
  Notification.create.mockImplementation(() => rejecting(state['Notification.create']));
  Feedback.findOne.mockImplementation(() => rejecting(state['Feedback.findOne']));
  Feedback.create.mockImplementation((argument) => {
    const rule = state['Feedback.create'];
    if (rule?.reject) return rejecting(rule);
    const result = clone(rule.resolve);
    for (const key of rule.copy_from_create_argument || []) result[key] = argument[key];
    return Promise.resolve(result);
  });
  const res = response();
  return { state, issue, res, req: { params: state.params, body: state.body, user: state.user } };
}

const updateExpected = {
  'WI-01': 200, 'WI-02': 400, 'WI-03': 400, 'WI-04': 400, 'WI-05': 404,
  'WI-06A': 403, 'WI-06B': 403, 'WI-07': 400, 'WI-08': 400, 'WI-09': 400,
  'WI-10A': 400, 'WI-10B': 400, 'WI-11': 200, 'WI-12A': 400, 'WI-12B': 400,
  'WI-13': 200, 'WI-14A': 400, 'WI-14B': 200, 'WI-15': 400, 'WI-16': 403,
  'WI-17': 200, 'WI-18': 'deny', 'WI-19': 'deny',
  'WI-X1': 500, 'WI-X2': 500, 'WI-X3': 500
};
const feedbackExpected = {
  'WF-01': 400, 'WF-02A': 400, 'WF-02B': 400, 'WF-02C': 400, 'WF-02D': 400,
  'WF-03': 400, 'WF-04': 400, 'WF-05A': 201, 'WF-05B': 201, 'WF-06': 404,
  'WF-07': 403, 'WF-08': 400, 'WF-09': 400, 'WF-10A': 400, 'WF-10B': 201,
  'WF-10C': 201, 'WF-11': 400, 'WF-12': 201, 'WF-13': 201, 'WF-14': 201,
  'WF-15': 201, 'WF-16': 201, 'WF-17': 400, 'WF-18': 400, 'WF-19': 201,
  'WF-20': 201, 'WF-21': 201, 'WF-MCC-04': 201, 'WF-MCC-06': 201,
  'WF-MCC-07': 201, 'WF-MCC-08': 201, 'WF-X1': 400, 'WF-X2': 500, 'WF-X3': 500
};

if (statusFixture.vectors.length !== 26 || feedbackFixture.vectors.length !== 34 ||
    statusFixture.vectors.some((row) => !Object.hasOwn(updateExpected, row.id)) ||
    feedbackFixture.vectors.some((row) => !Object.hasOwn(feedbackExpected, row.id))) {
  throw new Error('Fixture IDs and approved-oracle map differ');
}

describe('updateIssueStatus() approved structural vectors', () => {
  test.each(statusFixture.vectors)('$id: $observation_goal', async (vector) => {
    const { state, issue, res, req } = prepare(statusFixture, vector);
    const before = issue ? { status: issue.status, updates: clone(issue.updates) } : null;
    const originalError = console.error;
    console.error = jest.fn();
    try { await updateIssueStatus(req, res); } finally { console.error = originalError; }
    const expected = updateExpected[vector.id];
    if (expected === 'deny') {
      expect(res.statusCode).toBeGreaterThanOrEqual(400);
    } else {
      expect(res.statusCode).toBe(expected);
    }
    expect(res.json).toHaveBeenCalledTimes(1);
    if (expected === 200) {
      expect(issue.save).toHaveBeenCalledTimes(1);
      expect(issue.status).toBe(state.body.new_status);
      expect(issue.updates).toHaveLength(before.updates.length + 1);
      expect(Notification.create).toHaveBeenCalledTimes(1);
      expect(Notification.create.mock.calls[0][0].recipient_id).toBe(issue.student_id);
    } else if (issue && !['WI-X2', 'WI-X3'].includes(vector.id)) {
      expect(issue.status).toBe(before.status);
      expect(issue.updates).toEqual(before.updates);
      expect(issue.save).not.toHaveBeenCalled();
      expect(Notification.create).not.toHaveBeenCalled();
    }
    if (vector.id === 'WI-X2') expect(Notification.create).not.toHaveBeenCalled();
    if (vector.id === 'WI-X3') expect(issue.save).toHaveBeenCalledTimes(1);
  });
});

describe('submitFeedback() approved structural vectors', () => {
  test.each(feedbackFixture.vectors)('$id: $observation_goal', async (vector) => {
    const { state, issue, res, req } = prepare(feedbackFixture, vector);
    const now = jest.spyOn(Date, 'now').mockReturnValue(Date.parse(state.clock));
    const originalError = console.error;
    console.error = jest.fn();
    try { await submitFeedback(req, res); } finally { now.mockRestore(); console.error = originalError; }
    const expected = feedbackExpected[vector.id];
    expect(res.statusCode).toBe(expected);
    expect(res.json).toHaveBeenCalledTimes(1);
    if (expected === 201) {
      expect(Feedback.create).toHaveBeenCalledTimes(1);
      const created = Feedback.create.mock.calls[0][0];
      expect(created.issue_id).toBe(req.params.issue_id);
      expect(created.student_id).toBe(req.user.user_id);
      expect(res.body.feedback.rating).toBe(req.body.rating);
      expect(res.body.feedback.was_actually_resolved).toBe(req.body.was_actually_resolved);
      expect(Notification.create).toHaveBeenCalledTimes(res.body.escalated ? 2 : 1);
      expect(Notification.create.mock.calls[0][0].recipient_id).toBe(issue.assigned_to_admin_id);
    } else if (!['WF-X1', 'WF-X2', 'WF-X3'].includes(vector.id)) {
      expect(Feedback.create).not.toHaveBeenCalled();
      expect(Notification.create).not.toHaveBeenCalled();
    }
    if (vector.id === 'WF-X3') expect(Feedback.create).toHaveBeenCalledTimes(1);
  });
});
