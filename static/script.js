let _addObstacleMode = false;
let _obsStart = null;
let _obsRect = null;

function toggleAddObstacle() {
  _addObstacleMode = !_addObstacleMode;
  document.getElementById('addObsBtn').innerText = _addObstacleMode ? 'Cancel Add' : 'Add Obstacle';
  document.getElementById('addObsHint').style.display = _addObstacleMode ? '' : 'none';
  if (_addObstacleMode) {
    document.getElementById('canvas').style.cursor = 'crosshair';
  } else {
    document.getElementById('canvas').style.cursor = '';
    _obsStart = null;
    _obsRect = null;
    drawPath(window._currentPath, window._width, window._height, window._obstacles);
  }
}

// Canvas obstacle drawing handlers
const canvas = document.getElementById('canvas');
canvas.addEventListener('mousedown', function(e) {
  if (!_addObstacleMode) return;
  const rect = canvas.getBoundingClientRect();
  _obsStart = [((e.clientX - rect.left) / 2), ((e.clientY - rect.top) / 2)];
  _obsRect = null;
});
canvas.addEventListener('mousemove', function(e) {
  if (!_addObstacleMode || !_obsStart) return;
  const rect = canvas.getBoundingClientRect();
  const x2 = ((e.clientX - rect.left) / 2);
  const y2 = ((e.clientY - rect.top) / 2);
  const [x1, y1] = _obsStart;
  _obsRect = [Math.min(x1, x2), Math.min(y1, y2), Math.abs(x2 - x1), Math.abs(y2 - y1)];
  // Draw preview
  drawPath(window._currentPath, window._width, window._height, window._obstacles);
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = 'rgba(255,0,0,0.4)';
  ctx.fillRect(_obsRect[0]*2, _obsRect[1]*2, _obsRect[2]*2, _obsRect[3]*2);
});
canvas.addEventListener('mouseup', function(e) {
  if (!_addObstacleMode || !_obsStart) return;
  const rect = canvas.getBoundingClientRect();
  const x2 = ((e.clientX - rect.left) / 2);
  const y2 = ((e.clientY - rect.top) / 2);
  const [x1, y1] = _obsStart;
  const newObs = [Math.min(x1, x2), Math.min(y1, y2), Math.abs(x2 - x1), Math.abs(y2 - y1)];
  if (newObs[2] > 2 && newObs[3] > 2) {
    // Add to obstacles input
    let obsArr = [];
    try { obsArr = JSON.parse(document.getElementById('obstacles').value); } catch {}
    obsArr.push([Math.round(newObs[0]), Math.round(newObs[1]), Math.round(newObs[2]), Math.round(newObs[3])]);
    document.getElementById('obstacles').value = JSON.stringify(obsArr);
    // Always clear and redraw after adding obstacle
    window._currentPath = null;
    drawPath([], window._width, window._height, obsArr); // clear path, show new obstacle
    setTimeout(() => generate(), 100); // ensure backend recalculates path
  }
  _obsStart = null;
  _obsRect = null;
});
async function generate() {
  const feedback = document.getElementById('ui-feedback');
  feedback.style.display = 'none';
  try {
    const width = parseFloat(document.getElementById("width").value);
    const height = parseFloat(document.getElementById("height").value);
    let obstacles;
    try {
      obstacles = JSON.parse(document.getElementById("obstacles").value);
    } catch (e) {
      feedback.innerText = 'Invalid obstacles JSON!';
      feedback.style.display = '';
      return;
    }
    const step = parseFloat(document.getElementById("step")?.value || 10);
    const inflation = parseFloat(document.getElementById("inflation")?.value || 0);

    const response = await fetch("http://127.0.0.1:8000/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ width, height, obstacles, step, inflation }),
    });

    if (!response.ok) {
      feedback.innerText = `Error: ${response.status} - ${response.statusText}`;
      feedback.style.display = '';
      return;
    }

    const data = await response.json();
    let path;
    try {
      path = JSON.parse(data.trajectory_data);
    } catch (e) {
      feedback.innerText = 'Invalid path data from server!';
      feedback.style.display = '';
      return;
    }
    drawPath(path, width, height, obstacles);
  } catch (err) {
    feedback.innerText = 'Unexpected error: ' + err;
    feedback.style.display = '';
  }
}

function drawPath(path, width, height, obstacles) {
  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Draw obstacles
  ctx.save();
  ctx.fillStyle = "#ff4444";
  obstacles.forEach(([x, y, w, h]) => {
    ctx.beginPath();
    ctx.rect(x * 2, y * 2, w * 2, h * 2);
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#b00000';
    ctx.stroke();
  });
  ctx.restore();

  // Optionally: highlight if any path point is inside an obstacle (for debugging)
  if (Array.isArray(path) && path.length > 0 && obstacles.length > 0) {
    let points = [];
    if (Array.isArray(path[0])) {
      for (const seg of path) points = points.concat(seg);
    } else {
      points = path;
    }
    for (const [x, y] of points) {
      for (const [ox, oy, ow, oh] of obstacles) {
        if (x >= ox && x <= ox+ow && y >= oy && y <= oy+oh) {
          ctx.save();
          ctx.beginPath();
          ctx.arc(x*2, y*2, 7, 0, Math.PI*2);
          ctx.strokeStyle = '#ff00cc';
          ctx.lineWidth = 3;
          ctx.stroke();
          ctx.restore();
        }
      }
    }
  }

  // Draw path segments (list of list of points) and connect them
  ctx.save();
  ctx.lineWidth = 4;
  ctx.strokeStyle = "#1e90ff";
  ctx.setLineDash([8, 6]);
  let lastPoint = null;
  if (Array.isArray(path) && Array.isArray(path[0])) {
    // path is a list of segments
    for (let s = 0; s < path.length; s++) {
      const segment = path[s];
      if (segment.length < 1) continue;
      // Draw connecting line from last segment's end to this segment's start
      if (lastPoint && (segment[0][0] !== lastPoint[0] || segment[0][1] !== lastPoint[1])) {
        ctx.save();
        ctx.setLineDash([2, 8]);
        ctx.strokeStyle = '#ff00cc';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(lastPoint[0]*2, lastPoint[1]*2);
        ctx.lineTo(segment[0][0]*2, segment[0][1]*2);
        ctx.stroke();
        ctx.restore();
      }
      // Draw the segment itself
      ctx.beginPath();
      for (let i = 0; i < segment.length; i++) {
        let [x, y] = segment[i];
        if (i === 0) ctx.moveTo(x * 2, y * 2);
        else ctx.lineTo(x * 2, y * 2);
      }
      ctx.stroke();
      lastPoint = segment[segment.length - 1];
    }
  } else if (Array.isArray(path)) {
    // fallback: old flat path
    ctx.beginPath();
    for (let i = 0; i < path.length; i++) {
      let [x, y] = path[i];
      if (i === 0) ctx.moveTo(x * 2, y * 2);
      else ctx.lineTo(x * 2, y * 2);
    }
    ctx.stroke();
  }
  ctx.restore();

  // Draw path as a continuous polyline for clarity (with connections)
  if (Array.isArray(path) && Array.isArray(path[0])) {
    let allPoints = [];
    for (let s = 0; s < path.length; s++) {
      const segment = path[s];
      if (segment.length > 0) {
        if (allPoints.length > 0 && (segment[0][0] !== allPoints[allPoints.length-1][0] || segment[0][1] !== allPoints[allPoints.length-1][1])) {
          // Add the connecting point
          allPoints.push(segment[0]);
        }
        allPoints = allPoints.concat(segment);
      }
    }
    ctx.save();
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#00ff99';
    ctx.setLineDash([]);
    ctx.beginPath();
    let started = false;
    for (let i = 0; i < allPoints.length; i++) {
      if (!allPoints[i]) { started = false; continue; }
      let [x, y] = allPoints[i];
      if (!started) { ctx.moveTo(x * 2, y * 2); started = true; }
      else ctx.lineTo(x * 2, y * 2);
    }
    ctx.stroke();
    ctx.restore();
  }

  // Draw start and end markers
  ctx.save();
  ctx.fillStyle = '#00ff00';
  ctx.strokeStyle = '#003300';
  ctx.lineWidth = 2;
  let startPt = null, endPt = null;
  if (Array.isArray(path) && Array.isArray(path[0])) {
    for (let i = 0; i < path.length; i++) {
      if (path[i].length > 0) {
        if (!startPt) startPt = path[i][0];
        endPt = path[i][path[i].length-1];
      }
    }
  } else if (Array.isArray(path) && path.length > 0) {
    startPt = path[0];
    endPt = path[path.length-1];
  }
  if (startPt) {
    ctx.beginPath();
    ctx.arc(startPt[0]*2, startPt[1]*2, 6, 0, Math.PI*2);
    ctx.fill();
    ctx.stroke();
  }
  if (endPt) {
    ctx.beginPath();
    ctx.arc(endPt[0]*2, endPt[1]*2, 6, 0, Math.PI*2);
    ctx.fillStyle = '#ffcc00';
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();

  // save for playback
  window._currentPath = path;
  window._width = width;
  window._height = height;
  window._obstacles = obstacles;
}


let _playing = false;
let _animReq = null;
let _segIdx = 0;
let _ptIdx = 0;
let _lastFrameTime = 0;

function togglePlay() {
  _playing = !_playing;
  document.getElementById('playBtn').innerText = _playing ? 'Pause' : 'Play';
  if (_playing) startPlayback();
  else stopPlayback();
}

function startPlayback() {
  _segIdx = 0;
  _ptIdx = 0;
  animate();
}

function stopPlayback() {
  if (_animReq) cancelAnimationFrame(_animReq);
  _animReq = null;
}


function animate(ts) {
  const path = window._currentPath || [];
  const canvas = document.getElementById('canvas');
  const ctx = canvas.getContext('2d');
  const speed = parseInt(document.getElementById('speed').value, 10) || 30;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  // redraw obstacles
  ctx.fillStyle = 'red';
  (window._obstacles || []).forEach(([x, y, w, h]) => ctx.fillRect(x * 2, y * 2, w * 2, h * 2));

  // draw full path (all segments, light color)
  ctx.strokeStyle = '#d0e0ff';
  if (Array.isArray(path) && Array.isArray(path[0])) {
    for (const segment of path) {
      if (segment.length < 2) continue;
      ctx.beginPath();
      for (let i = 0; i < segment.length; i++) {
        let [x, y] = segment[i];
        if (i === 0) ctx.moveTo(x * 2, y * 2);
        else ctx.lineTo(x * 2, y * 2);
      }
      ctx.stroke();
    }
  }

  // draw animated trail and current position
  ctx.strokeStyle = 'blue';
  let done = false;
  if (Array.isArray(path) && Array.isArray(path[0])) {
    // path is a list of segments
    for (let s = 0; s <= _segIdx && s < path.length; s++) {
      const segment = path[s];
      if (segment.length < 2) continue;
      ctx.beginPath();
      for (let i = 0; i < segment.length; i++) {
        if (s === _segIdx && i > _ptIdx) break;
        let [x, y] = segment[i];
        if (i === 0) ctx.moveTo(x * 2, y * 2);
        else ctx.lineTo(x * 2, y * 2);
      }
      ctx.stroke();
    }
    // draw current position
    if (path[_segIdx] && path[_segIdx][_ptIdx]) {
      const [cx, cy] = path[_segIdx][_ptIdx];
      ctx.fillStyle = 'green';
      ctx.beginPath();
      ctx.arc(cx * 2, cy * 2, 4, 0, Math.PI * 2);
      ctx.fill();
    }
    // advance only if enough time has passed
    const now = ts || performance.now();
    const minDelay = 100 + (1000 - 10 * speed); // 100ms to 1100ms per step
    if (!_lastFrameTime) _lastFrameTime = now;
    if (now - _lastFrameTime >= minDelay) {
      _ptIdx += 1;
      if (path[_segIdx] && _ptIdx >= path[_segIdx].length) {
        _segIdx++;
        _ptIdx = 0;
      }
      _lastFrameTime = now;
    }
    if (_segIdx >= path.length) {
      done = true;
    }
  }
  if (done) {
    _playing = false;
    document.getElementById('playBtn').innerText = 'Play';
    return;
  }
  _animReq = requestAnimationFrame(animate);
}
