// Shared layout in 960px master coordinates for the print and custom photos.
function printLayout(frame) {
  const p = frame / 120, ease = t => t*t*(3-2*t);
  const ramp = (a,b) => ease(Math.max(0,Math.min(1,(p-a)/(b-a))));
  const rise = ramp(.48,.80), finish = ramp(.74,1);
  const slot = 480 - 120*(.04-1.89*rise-4.1*finish+1.82*(1.08-.18*rise));
  const w = 420-57*rise+278*finish, h = w*1.144;
  return { w,h,slot,top:slot-rise*h-(slot-h/2-475)*finish,angle:-.105*finish,finish };
}
