LIFE OS 25-module hub
======================

The authenticated, user-scoped module workspace now includes 25 modules across four areas:

- **Work:** Competitions, Opportunities, Projects, Applications, Learning and Skills.
- **Build:** Goals, Habits, Exercise, Nutrition, Books, Hobbies and Focus.
- **Connect:** People, Call Log, Events, Content and Socials.
- **You:** AI Coach, Journal, Gratitude, Medical, Weekly Review, Wins and Profile.

Every module uses the same private record workflow: create, list, edit title and notes, update status and optional date/details, and delete. The API accepts only the allowlisted module keys and scopes every record to the signed-in user. Alembic revision 0002_modules creates the shared records table without changing existing data.

Scope notes: these are practical record workspaces, not external integrations. AI Coach does not call a live LLM; Socials does not publish; Call Log does not place calls; Applications does not submit applications; Nutrition is a manual log, not medical advice; Gratitude stores personal reflections; Medical is not an emergency service or certified medical-record provider. Offline PWA, guest mode, live AI, push notifications and external integrations need separate work and security review.
