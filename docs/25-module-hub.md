LIFE OS 25-module hub
======================

Adds a user-scoped record workflow for Competitions, Opportunities, Projects, Learning, Skills, Goals, Habits, Exercise, Books, Hobbies, Focus, People, Call Log, Events, Content, Socials, AI Coach, Journal, Medical, Weekly Review, Wins and Profile. Each module supports create, list, edit, status and delete via the authenticated /modules API. Records are scoped to the signed-in user. Alembic revision 0002_modules creates the table without changing existing data.

Scope notes: this is a generic record workspace, not an external integration. AI Coach does not call a live LLM; Socials does not publish; Call Log does not place calls; Medical is not an emergency service or certified medical-record provider. Offline PWA, guest mode, live AI, push notifications and external integrations need separate work and security review.
