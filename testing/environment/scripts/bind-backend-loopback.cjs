// The application omits the listening address. Restrict it for local runs.
const { Server } = require('node:net');
const listen = Server.prototype.listen;

Server.prototype.listen = function (port, ...args) {
  if (String(port) === process.env.PORT && typeof args[0] === 'function') {
    return listen.call(this, port, '127.0.0.1', ...args);
  }
  return listen.call(this, port, ...args);
};
