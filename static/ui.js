// UI helpers: ripple effect, floating label support, autofocus and simple validation
document.addEventListener('click', function(e){
  const btn = e.target.closest('button');
  if(!btn) return;
  if(!btn.classList.contains('ripple')) return;

  const rect = btn.getBoundingClientRect();
  const ink = document.createElement('span');
  ink.className = 'ink';
  const size = Math.max(rect.width, rect.height);
  ink.style.width = ink.style.height = size + 'px';
  ink.style.left = (e.clientX - rect.left - size/2) + 'px';
  ink.style.top = (e.clientY - rect.top - size/2) + 'px';
  btn.appendChild(ink);
  setTimeout(()=>ink.remove(), 700);
});

// Autofocus username on login
window.addEventListener('load', ()=>{
  const u = document.querySelector('input[data-autofocus]');
  if(u) u.focus();

  // show simple validation text when form invalid
  document.querySelectorAll('form').forEach(f=>{
    f.addEventListener('submit', (ev)=>{
      if(!f.checkValidity()){
        ev.preventDefault();
        const v = f.querySelector('.validation');
        if(v){v.classList.add('show'); setTimeout(()=>v.classList.remove('show'), 3500)}
      }
    })
  })
  
  // Floating label: add 'filled' class when inputs have value
  document.querySelectorAll('.field input').forEach(inp=>{
    const toggle = ()=>{
      const fld = inp.closest('.field');
      if(!fld) return;
      if(inp.value && inp.value.trim() !== '') fld.classList.add('filled'); else fld.classList.remove('filled');
    };
    inp.addEventListener('input', toggle);
    inp.addEventListener('change', toggle);
    // init
    toggle();
    // handle browser autofill which may occur after load
    setTimeout(toggle, 250);
    // also check again shortly in case autofill is delayed
    setTimeout(toggle, 1200);
  });
});
