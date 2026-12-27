const path = require('node:path');

module.exports = {
  rootDir: path.resolve(__dirname, '../..'),
  testEnvironment: 'node',
  testMatch: ['<rootDir>/testing/white-box-testing/white_box.test.cjs'],
  collectCoverageFrom: [
    '<rootDir>/backend/controllers/issues.controller.js',
    '<rootDir>/backend/controllers/feedback.controller.js'
  ],
  coverageProvider: 'babel',
  coverageReporters: ['json', 'html', 'text-summary'],
  coverageDirectory: path.join(__dirname, 'results', process.env.DSIMS_WB_RUN_ID || 'white-box-unidentified', 'coverage'),
  clearMocks: true
};
