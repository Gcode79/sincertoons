/* The printable's only behaviour: a print button for people who arrived from an
   email link on a phone and have no obvious way to reach the print dialog.
   Kept external so the page can run under a strict Content-Security-Policy. */
(function () {
  'use strict';
  var btn = document.getElementById('printBtn');
  if (!btn) { return; }
  btn.addEventListener('click', function () { window.print(); });
}());
