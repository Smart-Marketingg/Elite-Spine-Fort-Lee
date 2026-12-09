// ============================================================
//  Redirect map — old Wix paths → new internal pages
//  Used by 404 page as a client-side fallback for static hosts
//  that don't process the _redirects file.
// ============================================================
window.REDIRECT_MAP = {
  // Home / thank-you
  "/thankyou": "/thank-you",

  // Services & individual treatment pages → services section
  "/services": "/conditions-services#services",
  "/physical-therapy": "/physical-therapy-fort-lee-nj",
  "/chiropractic-care": "/chiropractic-care-fort-lee-nj",
  "/extracorporeal-shockwave-therapy": "/shockwave-therapy-fort-lee-nj",
  "/active-release-technique-art": "/active-release-technique-fort-lee-nj",
  "/copy-of-pre-post-operation": "/dry-needling-fort-lee-nj",   // Dry Needling
  "/pre-post-operation": "/pre-post-op-rehab-fort-lee-nj",
  "/pre-post-natal-care": "/conditions-services#services",
  "/deep-tissue-laser-therapy": "/deep-tissue-laser-therapy-fort-lee-nj",
  "/graston-technique": "/graston-technique-fort-lee-nj",
  "/massage-therapy": "/massage-therapy-fort-lee-nj",
  "/therapeutic-taping": "/conditions-services#services",
  "/occupational-therapy": "/conditions-services#services",

  "/dry-needling": "/dry-needling-fort-lee-nj",

  // About / team
  "/about-us": "/#about",
  "/our-team": "/team",
  "/our-session": "/#resources",

  // Location / contact
  "/our-location": "/#contact",
  "/contact-us-1": "/#contact",
  "/free-consultation": "/#request",

  // Insurance & blog
  "/insurance": "/insurance",
  "/insurance-1": "/insurance",
  "/blog": "/blog"
};
