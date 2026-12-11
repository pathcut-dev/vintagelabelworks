/* =====================================================================
   SITE SETTINGS - the one file to edit for the name, links and the contact form.
   ===================================================================== */
window.SITE = {
  name: "Vintage Label Works",
  byline: "by MattBlast",
  instagram: "https://www.instagram.com/mattblast/",
  garageJournal: "https://www.garagejournal.com/forum/threads/vintage-grinder-sticker-reproduction.356439/",

  // CONTACT FORM. The form posts to our own Supabase edge function (server/vlw-contact), which emails the
  // message and its files to you through Resend. The address it sends to is kept there, not in this page.
  contactUrl: "https://dpqjcqdjounlocyptqht.supabase.co/functions/v1/vlw-contact",
};
