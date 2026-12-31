// Ends the January sale without anyone having to edit the page: from this moment the parts marked "in-sale" are hidden
// and those marked "after-sale" show (assets/site.css). It is when January 31, 2027 is over everywhere on earth, and the
// same moment as SALE_ENDS in the app (book-to-tree-app, price.py), which is what takes the 30% off.
if (Date.now() >= Date.UTC(2027, 1, 1, 12)) document.documentElement.classList.add("sale-over");
