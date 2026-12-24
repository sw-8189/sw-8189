/* Orthographic ray intersections keep the rings, their shadow and the globe in 3D. */
(() => {
  "use strict";
  const canvas = document.querySelector("#form");
  const still = document.querySelector("#still");
  const controls = document.querySelector("figcaption");
  const toggle = document.querySelector("#play");
  const swatches = [...document.querySelectorAll("[data-climate]")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const gl = canvas.getContext("webgl", { alpha: true, premultipliedAlpha: false, antialias: false });
  if (!gl) return;

  const vertex = `
    attribute vec2 vertex;
    varying vec2 uv;
    void main() {
      uv = vertex;
      gl_Position = vec4(vertex, 0., 1.);
    }`;
  const fragment = `
    precision highp float;
    varying vec2 uv;
    uniform sampler2D clouds;
    uniform vec2 resolution;
    uniform vec3 view;
    uniform vec3 dark, sea, ice, rim;
    const vec3 sun = vec3(-.792, .57, .216);
    const float pi = 3.14159265;

    // Narrow separated ice belts, including an outer band of dusty fragments.
    float belt(float r, float edge) {
      float body = smoothstep(1.19,1.53,r) * (1.-smoothstep(1.62,1.70,r));
      float outer = smoothstep(1.701,1.716,r) * (1.-smoothstep(1.89,1.94,r));
      float lines = .75+.10*sin(r*119.)+.08*cos(r*228.)+.07*sin(r*420.);
      float filament = 1.-smoothstep(edge,edge*2.,abs(r-1.987));
      float inner = smoothstep(1.12,1.18,r)*(1.-smoothstep(1.42,1.5,r));
      return clamp((body+.68*outer+.19*inner)*lines+.48*filament,0.,1.);
    }

    void main() {
      float scale = min(resolution.x/4.24,resolution.y/2.91);
      float pixel = 1./scale;
      vec2 p = uv*resolution*.5/scale;
      float roll = view.z, tilt = view.y;
      vec2 east = vec2(cos(roll),sin(roll));
      vec2 north = vec2(-east.y,east.x);
      vec3 axis = vec3(north*cos(tilt),sin(tilt));
      vec3 meridian = cross(vec3(east,0.),axis);
      float r = length(p);
      float z = sqrt(max(0.,1.-r*r));
      vec3 N = vec3(p,z);
      float light = dot(N,sun);
      float lit = smoothstep(-.35,.78,light);
      float polar = dot(N,axis);
      float longitude = atan(dot(p,east),dot(N,meridian));
      vec2 st = vec2(.5+longitude/(2.*pi)+view.x, .5-asin(clamp(polar,-1.,1.))/pi);
      vec3 cloud = texture2D(clouds,st).rgb;
      float value = smoothstep(.10,.93,cloud.r);
      vec3 albedo = mix(dark,sea,smoothstep(.0,.68,value));
      albedo = mix(albedo,ice,smoothstep(.46,1.,value));
      albedo += (cloud.b-.5)*.078;

      // The sun is a directional light. Cast a second ray towards it for the ring shadow.
      float distanceToBelt = -polar/max(.03,dot(sun,axis));
      float shadowRadius = length(N+distanceToBelt*sun);
      float shadow = distanceToBelt>0. ? 1.-.70*belt(shadowRadius,.003) : 1.;
      float diffuse = .025+.94*pow(max(0.,light),.68);
      vec3 globe = albedo*diffuse*shadow + dark*.11;
      globe += rim*(.04+.32*lit)*pow(1.-z,2.);
      globe += (ice*.8+vec3(.19))*pow(1.-z,4.)*(.13+lit);
      globe += sea*.11*pow(max(0.,dot(N,vec3(.7,-.6,.3))),3.);
      float globeAlpha = 1.-smoothstep(1.-pixel,1.+pixel,r);
      float fade = max(0.,r-1.);
      float halo = (.4*exp(-fade*19.)+.18*exp(-fade*5.)+.48*exp(-fade*108.))*(.13+lit);
      vec3 color = mix(rim*halo,globe,globeAlpha);
      float alpha = globeAlpha+(1.-globeAlpha)*max(.0,halo);

      float ringZ = -dot(axis.xy,p)/axis.z;
      vec3 ringPoint = vec3(p,ringZ);
      float radius = length(ringPoint);
      if (radius<2.03 && radius>1.1 && (r>=1. || ringZ>z)) {
        float strength = belt(radius,pixel*.89);
        float fleck = fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.545);
        float behind = dot(ringPoint,sun);
        float occlusion = length(ringPoint - behind*sun);
        float sunlight = behind<0. ? smoothstep(.91,1.02,occlusion) : 1.;
        vec3 dust = mix(ice,rim,.5+.34*sin(radius*22.));
        dust = mix(dust,vec3(.83,.88,1.),.32);
        dust *= (.91+.19*fleck)*(.095+.98*sunlight);
        float opacity = min(.98,strength*1.09);
        color = mix(color,dust,opacity);
        alpha += (1.-alpha)*opacity;
      }

      // A small cratered companion, well outside the main belts.
      vec2 moon = (p - vec2(-1.38,.68))/.092;
      float mr = length(moon);
      vec3 m = vec3(moon,sqrt(max(0.,1.-mr*mr)));
      vec3 rock = texture2D(clouds,m.xy*.047+.43).rgb;
      float ml = max(0.,dot(m,sun));
      float ma = 1.-smoothstep(1.-pixel*10.,1.+pixel*10.,mr);
      vec3 lunar = mix(rim,ice,.6)*(.042+ml*(.43+.8*rock.g)) + vec3(.02,.025,.07);
      color = mix(color,lunar,ma);
      alpha = mix(alpha,1.,ma);
      gl_FragColor = vec4(color/max(.00001,alpha),alpha);
    }`;

  const palettes = {
    glacier: ["#122868","#348fe2","#c9fffa","#5dceff"],
    aurora:  ["#123b60","#0fbcae","#eeffe2","#6bfbe8"],
    dusk:    ["#38266f","#9b80ef","#ffe5c9","#c2a7ff"]
  };
  let palette = "glacier";
  let spin = !motion.matches;
  let longitude = 0, tilt = .30, roll = .35, hover = 0, drag = null;
  let last = 0, frame = 0, inView = true, active = false, uniforms;
  const image = new Image();

  function compile(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    return shader;
  }

  function initialize() {
    const program = gl.createProgram();
    gl.attachShader(program, compile(gl.VERTEX_SHADER, vertex));
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, fragment));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
    const position = gl.getAttribLocation(program, "vertex");
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
    uniforms = {};
    for (const name of ["resolution", "view", "dark", "sea", "ice", "rim"]) {
      uniforms[name] = gl.getUniformLocation(program, name);
    }
    active = true;
    canvas.hidden = false;
    still.hidden = true;
    controls.hidden = false;
    selectPalette(palette);
    setSpin(spin);
  }

  function selectPalette(name) {
    palette = name;
    swatches.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.climate === name)));
    const channels = ["dark","sea","ice","rim"];
    palettes[name].forEach((hex,i) => {
      const rgb = hex.slice(1).match(/../g).map(two => parseInt(two,16)/255);
      gl.uniform3fv(uniforms[channels[i]], rgb);
    });
    document.documentElement.dataset.sky = name;
    schedule();
  }

  function setSpin(value) {
    spin = value;
    toggle.classList.toggle("paused", !value);
    toggle.title = value ? "Pause rotation" : "Resume rotation";
    toggle.setAttribute("aria-label", toggle.title);
    last = 0;
    schedule();
  }

  function draw(time) {
    frame = 0;
    if (!active || !inView || document.hidden) return;
    const ratio = Math.min(devicePixelRatio || 1, 2, 1680/canvas.clientWidth);
    const width = Math.round(canvas.clientWidth*ratio);
    const height = Math.round(canvas.clientHeight*ratio);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
      gl.viewport(0,0,width,height);
    }
    if (last && spin) longitude = (longitude + Math.min(70,time-last)*.000020) % 1;
    last = time;
    gl.uniform2f(uniforms.resolution,width,height);
    gl.uniform3f(uniforms.view, longitude, tilt, roll + hover);
    gl.drawArrays(gl.TRIANGLES,0,3);
    if (spin) schedule();
  }

  function schedule() {
    if (active && inView && !document.hidden && !frame) frame = requestAnimationFrame(draw);
  }

  function start() {
    try {
      initialize();
    } catch (error) {
      console.warn("Planet renderer unavailable",error.message);
      fallback();
    }
  }

  function fallback() {
    active = false;
    canvas.hidden = true;
    still.hidden = false;
    controls.hidden = true;
  }

  function turn(dx, dy) {
    longitude = (longitude - dx*.0013) % 1;
    tilt = Math.max(.10, Math.min(.68, tilt + dy*.003));
    roll = Math.max(-.62, Math.min(.62, roll + dx*.00084));
    schedule();
  }

  canvas.addEventListener("webglcontextlost", event => { event.preventDefault(); fallback(); });
  canvas.addEventListener("webglcontextrestored", start);
  toggle.addEventListener("click", () => setSpin(!spin));
  swatches.forEach(button => button.addEventListener("click", () => selectPalette(button.dataset.climate)));
  document.querySelector("#reset").addEventListener("click", () => {
    longitude = 0; tilt = .30; roll = .35; hover = 0;
    selectPalette("glacier");
    setSpin(!motion.matches);
  });
  canvas.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    drag = {id:event.pointerId,x:event.clientX,y:event.clientY};
    canvas.setPointerCapture(event.pointerId);
    setSpin(false);
  });
  canvas.addEventListener("pointermove", event => {
    if (drag?.id === event.pointerId) {
      turn(event.clientX-drag.x,event.clientY-drag.y);
      drag.x = event.clientX;
      drag.y = event.clientY;
    } else if (spin && !motion.matches && event.pointerType === "mouse") {
      hover = .10*(event.offsetY/canvas.clientHeight-.5);
    }
  });
  canvas.addEventListener("lostpointercapture", () => { drag = null; });
  canvas.addEventListener("keydown", event => {
    if (event.key === " ") {
      event.preventDefault();
      setSpin(!spin);
      return;
    }
    const step = {ArrowLeft:[-24,0],ArrowRight:[24,0],ArrowUp:[0,-18],ArrowDown:[0,18]}[event.key];
    if (step) {
      event.preventDefault();
      setSpin(false);
      turn(...step);
    }
  });
  new ResizeObserver(schedule).observe(canvas.parentElement);
  new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    last = 0;
    schedule();
  }).observe(canvas.parentElement);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  motion.addEventListener("change", event => setSpin(!event.matches));
  image.onload = start;
  image.src = "assets/clouds.webp";
})();
