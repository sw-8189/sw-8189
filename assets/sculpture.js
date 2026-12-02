/* The same (2, 3) torus knot as the cover and GitHub model, lit in real time. */
(() => {
  "use strict";
  const canvas = document.querySelector("#form");
  const still = document.querySelector("#still");
  const controls = document.querySelector(".tools");
  const hint = document.querySelector("#hint");
  const toggle = document.querySelector("#play");
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const gl = canvas.getContext("webgl", {alpha: true, antialias: true, powerPreference: "low-power"});
  if (!gl) return;

  const tau = Math.PI * 2;
  const home = {yaw: -17 * Math.PI / 180, pitch: 29 * Math.PI / 180};
  let yaw = home.yaw, pitch = home.pitch, spinning = !reducedMotion.matches;
  let visible = true, frame = 0, lastTime = 0, drag = null, lost = false;
  let uniforms;
  const around = 36, along = 864;

  const vertex = `
    attribute vec3 point;
    attribute vec3 normal;
    attribute vec2 surface;
    uniform vec2 aspect;
    uniform vec3 angle;
    varying vec3 n;
    varying vec2 uv;
    varying float depth;
    vec3 rotate(vec3 v) {
      vec3 c=cos(angle), s=sin(angle);
      v=vec3(c.x*v.x+s.x*v.z, v.y, -s.x*v.x+c.x*v.z);
      v=vec3(v.x, c.y*v.y-s.y*v.z, s.y*v.y+c.y*v.z);
      return vec3(c.z*v.x-s.z*v.y, s.z*v.x+c.z*v.y, v.z);
    }
    void main() {
      vec3 p=rotate(point);
      n=rotate(normal);
      uv=surface;
      depth=p.z;
      float perspective=9.5/(9.5-p.z);
      gl_Position=vec4(p.xy*vec2(1.,-1.)*aspect*perspective+vec2(0.,.035), -p.z*.12, 1.);
    }`;
  const fragment = `
    #ifdef GL_FRAGMENT_PRECISION_HIGH
    precision highp float;
    #else
    precision mediump float;
    #endif
    varying vec3 n;
    varying vec2 uv;
    varying float depth;
    void main() {
      vec3 N=normalize(n);
      vec3 L=normalize(vec3(-.55,-.74,.75));
      vec3 H=normalize(L+vec3(0.,0.,1.));
      float diffuse=max(dot(N,L),0.);
      float sheen=pow(max(dot(N,H),0.),24.);
      float rim=pow(1.-clamp(N.z,0.,1.),3.);
      float rib=.5+.5*cos(uv.x*6.2831853*144.);
      float recess=mix(.68,1.,smoothstep(.12,.84,rib));
      float ambient=.80+clamp(depth*.11,-.18,.18);
      vec3 clay=mix(vec3(.34,.070,.034),vec3(.98,.345,.135),clamp(.19+.81*diffuse,0.,1.));
      vec3 color=clay*recess*ambient + vec3(.32,.21,.14)*sheen + vec3(.105,.065,.034)*rim;
      gl_FragColor=vec4(color,1.);
    }`;

  function center(t) {
    const r = 1.68 + .76 * Math.cos(3*t);
    return [r*Math.cos(2*t), r*Math.sin(2*t), .96*Math.sin(3*t)];
  }
  function unit(v) {
    const length = Math.hypot(...v);
    return v.map(x => x / length);
  }
  function cross([a,b,c], [x,y,z]) { return [b*z-c*y,c*x-a*z,a*y-b*x]; }
  function difference(a,b) { return a.map((x,i) => x-b[i]); }

  function makeMesh() {
    const stride = around + 1;
    const points = [], vertices = [], indices = [];
    for (let i=0; i<=along; i++) {
      const t=tau*i/along, c=center(t);
      const tangent=unit(difference(center(t+.001),center(t-.001)));
      const a=unit(cross(tangent,[0,0,1])), b=cross(tangent,a);
      const radius=.40+.015*Math.cos(144*t);
      for (let j=0; j<=around; j++) {
        const angle=tau*j/around;
        points.push(c.map((x,k) => x+radius*(a[k]*Math.cos(angle)+b[k]*Math.sin(angle))));
      }
    }
    for (let i=0; i<=along; i++) {
      for (let j=0; j<=around; j++) {
        const k=i*stride+j;
        const du=difference(points[((i+1)%along)*stride+j],points[((i+along-1)%along)*stride+j]);
        const dv=difference(points[i*stride+(j+1)%around],points[i*stride+(j+around-1)%around]);
        vertices.push(...points[k], ...unit(cross(dv,du)), i/along, j/around);
        if (i<along && j<around) indices.push(k,k+1,k+stride,k+1,k+stride+1,k+stride);
      }
    }
    return {vertices:new Float32Array(vertices),indices:new Uint16Array(indices)};
  }
  const mesh = makeMesh();

  function shader(type, source) {
    const obj = gl.createShader(type);
    gl.shaderSource(obj, source);
    gl.compileShader(obj);
    if (!gl.getShaderParameter(obj,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(obj));
    return obj;
  }
  function initialize() {
    const program = gl.createProgram();
    gl.attachShader(program,shader(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fragment));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER,mesh.vertices,gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,mesh.indices,gl.STATIC_DRAW);
    for (const [name,size,offset] of [["point",3,0],["normal",3,12],["surface",2,24]]) {
      const slot=gl.getAttribLocation(program,name);
      gl.enableVertexAttribArray(slot);
      gl.vertexAttribPointer(slot,size,gl.FLOAT,false,32,offset);
    }
    uniforms = {aspect:gl.getUniformLocation(program,"aspect"),angle:gl.getUniformLocation(program,"angle")};
    gl.enable(gl.DEPTH_TEST);
    canvas.hidden=false;
    still.hidden=true;
    controls.hidden=false;
    hint.textContent="Drag to rotate";
  }
  function setSpinning(value) {
    spinning=value;
    toggle.classList.toggle("stopped",!value);
    toggle.title=value ? "Pause rotation" : "Resume rotation";
    toggle.setAttribute("aria-label",toggle.title);
    lastTime=0;
    schedule();
  }
  function draw(time) {
    frame=0;
    if (lost || !visible || document.hidden) return;
    const ratio=Math.min(devicePixelRatio||1,2);
    const width=Math.max(1,Math.round(canvas.clientWidth*ratio));
    const height=Math.max(1,Math.round(canvas.clientHeight*ratio));
    if (canvas.width!==width || canvas.height!==height) {
      canvas.width=width; canvas.height=height;
    }
    if (lastTime && spinning) yaw+=Math.min((time-lastTime)/1000,.05)*.12;
    lastTime=time;
    gl.viewport(0,0,width,height);
    gl.clearColor(0,0,0,0);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const scale=Math.min(width,height)/3.16;
    gl.uniform2f(uniforms.aspect,scale/width,scale/height);
    gl.uniform3f(uniforms.angle,yaw,pitch,-24*Math.PI/180);
    gl.drawElements(gl.TRIANGLES,mesh.indices.length,gl.UNSIGNED_SHORT,0);
    if (spinning) schedule();
  }
  function schedule() {
    if (!frame && visible && !document.hidden && !lost) frame=requestAnimationFrame(draw);
  }
  function fallback() {
    lost=true;
    canvas.hidden=true; still.hidden=false; controls.hidden=true;
    hint.textContent="Parametric sculpture";
  }
  try { initialize(); } catch { fallback(); return; }
  canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); fallback(); });
  canvas.addEventListener("webglcontextrestored", () => {
    try { initialize(); lost=false; schedule(); } catch { fallback(); }
  });
  toggle.addEventListener("click",() => setSpinning(!spinning));
  document.querySelector("#reset").addEventListener("click",() => {
    yaw=home.yaw; pitch=home.pitch;
    setSpinning(!reducedMotion.matches);
  });
  canvas.addEventListener("pointerdown",e => {
    if (!e.isPrimary || e.button!==0) return;
    drag={id:e.pointerId,x:e.clientX,y:e.clientY};
    canvas.setPointerCapture(e.pointerId);
    setSpinning(false);
  });
  canvas.addEventListener("pointermove",e => {
    if (drag?.id!==e.pointerId) return;
    yaw+=(e.clientX-drag.x)*.009; pitch-=(e.clientY-drag.y)*.009;
    drag.x=e.clientX; drag.y=e.clientY;
    schedule();
  });
  canvas.addEventListener("lostpointercapture",() => { drag=null; });
  canvas.addEventListener("keydown",e => {
    if (e.key===" ") { e.preventDefault(); setSpinning(!spinning); return; }
    const delta={ArrowLeft:[-.13,0],ArrowRight:[.13,0],ArrowUp:[0,.13],ArrowDown:[0,-.13]}[e.key];
    if (!delta) return;
    e.preventDefault();
    yaw+=delta[0]; pitch+=delta[1]; setSpinning(false);
  });
  new ResizeObserver(schedule).observe(canvas.parentElement);
  new IntersectionObserver(([entry]) => {
    visible=entry.isIntersecting; lastTime=0; schedule();
  }).observe(canvas);
  document.addEventListener("visibilitychange",() => { lastTime=0; schedule(); });
  reducedMotion.addEventListener("change",e => setSpinning(!e.matches));
  setSpinning(spinning);
})();
