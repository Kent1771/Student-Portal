// small helpers: toggle password visibility and simple nav switch for demo
document.addEventListener("DOMContentLoaded", ()=>{

  // toggle eye icons on auth pages
  document.querySelectorAll('.eye').forEach(icon=>{
    icon.addEventListener('click', e=>{
      const wrap = e.target.closest('.password-wrap');
      if(!wrap) return;
      const input = wrap.querySelector('input');
      if(input.type==='password'){ input.type='text'; e.target.textContent='🙈' }
      else{ input.type='password'; e.target.textContent='👁️' }
    });
  });

  // demo-only: clickable course rows that collapse details (dashboard)
  document.querySelectorAll('.course-item').forEach(el=>{
    el.addEventListener('click', ()=> el.classList.toggle('open'));
  });

});