(function () {
  'use strict';

  const BAUD_RATE = 115200;
  const MAX_LINE_LENGTH = 64;
  const PULSE_MS = 800;
  const HANDSHAKE_TIMEOUT_MS = 6500;
  const CONNECTION_LOST = 'Controller disconnected. Reconnect the ESP32 to continue.';

  window.bindPacmanSerial = function (button, status, onConnectionChange, onInput) {
    const encoder = new TextEncoder();
    let active = null;
    let ledMask = 0;

    function write(session, line) {
      // A stalled port should not accumulate writes. The next heartbeat restores the LEDs.
      if (session.closing || session.pendingWrites >= 16) return;
      session.pendingWrites++;
      session.writer.write(encoder.encode(line + '\n')).catch(function () {
        stop(session, CONNECTION_LOST);
      }).finally(function () {
        session.pendingWrites--;
      });
    }

    function send(line) {
      if (active && active.ready) write(active, line);
    }

    function stop(session, message, turnOff) {
      if (session.closing) return;
      session.closing = true;
      session.message = message;
      clearInterval(session.timer);
      button.disabled = true;
      if (session.ready) {
        if (turnOff) {
          session.finalWrite = Promise.race([
            session.writer.write(encoder.encode('OFF\n')).catch(function () {}),
            new Promise(function (resolve) { setTimeout(resolve, 300); })
          ]);
        }
        onConnectionChange(false);
      }
      // Cancel the pending read before releasing its stream lock in listen().
      session.reader.cancel().catch(function () {});
    }

    function acceptLine(session, line) {
      if (line === 'PACMAN 1') {
        if (!session.ready) {
          status.textContent = 'Controller connected.';
          onConnectionChange(true);
          session.ready = true;
        }
        // A fresh banner can also mean the board was reset while the port stayed open.
        write(session, 'LED ' + ledMask);
      } else if (session.ready) {
        onInput(line);
      }
    }

    async function listen(session) {
      const decoder = new TextDecoder();
      let line = '';
      let discard = false;
      try {
        while (!session.closing) {
          const chunk = await session.reader.read();
          if (chunk.done || session.closing) break;
          for (const character of decoder.decode(chunk.value, { stream: true })) {
            if (character === '\n') {
              if (!discard) acceptLine(session, line.replace(/\r$/, ''));
              line = '';
              discard = false;
            } else if (!discard) {
              if (line.length === MAX_LINE_LENGTH) discard = true;
              else line += character;
            }
          }
        }
        stop(session, CONNECTION_LOST);
      } catch (error) {
        stop(session, CONNECTION_LOST);
      } finally {
        session.reader.releaseLock();
        if (session.finalWrite) await session.finalWrite;
        session.writer.releaseLock();
        await session.port.close().catch(function () {});
        active = null;
        status.textContent = session.message;
        button.textContent = 'Connect ESP32';
        button.disabled = false;
      }
    }

    async function connect() {
      button.disabled = true;
      status.textContent = 'Choose the ESP32 serial port.';
      let port;
      let reader;
      let writer;
      let opened = false;
      try {
        port = await navigator.serial.requestPort();
        await port.open({ baudRate: BAUD_RATE });
        opened = true;
        reader = port.readable.getReader();
        writer = port.writable.getWriter();
      } catch (error) {
        if (reader) reader.releaseLock();
        if (writer) writer.releaseLock();
        if (opened) await port.close().catch(function () {});
        status.textContent = error.name === 'NotFoundError' ? 'No serial port selected.' :
          'Could not open the serial port. Close Arduino Serial Monitor and try again.';
        button.disabled = false;
        return;
      }

      const session = { port, reader, writer, ready: false, closing: false, pendingWrites: 0 };
      active = session;
      status.textContent = 'Waiting for the ESP32 sketch…';
      button.textContent = 'Disconnect ESP32';
      button.disabled = false;
      const startedAt = performance.now();
      session.timer = setInterval(function () {
        if (session.ready) {
          write(session, 'LED ' + ledMask);
        } else if (performance.now() - startedAt >= HANDSHAKE_TIMEOUT_MS) {
          stop(session, 'ESP32 did not answer. Check that PacmanController is uploaded.');
        } else {
          write(session, 'HELLO');
        }
      }, PULSE_MS);
      write(session, 'HELLO');
      await listen(session);
    }

    if (!window.isSecureContext || !navigator.serial || typeof navigator.serial.requestPort !== 'function') {
      button.disabled = true;
      status.textContent = 'For USB control, open the game in desktop Chrome or Edge.';
    } else {
      button.disabled = false;
      button.addEventListener('click', function () {
        if (active) stop(active, 'Controller disconnected.', true);
        else connect();
      });
      navigator.serial.addEventListener('disconnect', function (event) {
        if (active && (event.target === active.port || event.port === active.port)) {
          stop(active, CONNECTION_LOST);
        }
      });
      document.addEventListener('visibilitychange', function () {
        if (!document.hidden) send('LED ' + ledMask);
      });
    }

    return {
      setLeds: function (mask) {
        if (mask === ledMask) return;
        ledMask = mask;
        send('LED ' + ledMask);
      },
      beep: function (milliseconds) { send('BEEP ' + milliseconds); }
    };
  };
})();
