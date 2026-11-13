COMPOSE = podman compose

help:
	@echo "Database commands:"
	@echo "  make current    Show current Alembic revision"
	@echo "  make upgrade    Upgrade database to head"
	@echo "  make downgrade  Downgrade one revision"
	@echo "  make revision   Create a new migration"
	@echo "  make history    Show migration history"
	@echo "  make dump       Backup database"
	@echo "  make restore    Restore database backup"
	@echo "  make erd        Generate ERD"

#Alembic command
# ALEMBIC = $(COMPOSE) exec backend alembic
ALEMBIC = $(COMPOSE) run --rm backend alembic

upgrade:
	cd .. && $(ALEMBIC) upgrade head

revision:
	cd .. && $(COMPOSE) run --rm backend alembic revision --autogenerate -m "$(name)"

# revision:
#     @read -p "Migration name: " name; \
#     cd .. && $(ALEMBIC) revision --autogenerate -m "$$name"

downgrade:
	cd .. && $(ALEMBIC) downgrade -1

heads:
	cd .. && $(COMPOSE) run --rm backend alembic heads

current:
	cd .. && $(COMPOSE) run --rm backend alembic current

history:
	cd .. && $(COMPOSE) run --rm backend alembic history --verbose

merge:
	cd .. && $(COMPOSE) run --rm backend alembic merge heads -m "merge heads"

#SQL save command
dump:
	@mkdir -p dumps
	@$(COMPOSE) exec -T postgresql sh -c 'pg_dump -U "$$POSTGRES_USER" -d "$$POSTGRES_DB" -Fc' > dumps/database.dump
	@echo "Database saved to dumps/database.dump"

restore:
	cd .. && $(COMPOSE) exec -T postgresql sh -c 'pg_restore -U "$$POSTGRES_USER" -d "$$POSTGRES_DB" --clean --if-exists' < postgresql/dumps/database.dump


#ERD
erd:
	rm -f erd/erd.html
	@mkdir -p erd
	cd .. && $(COMPOSE) exec backend \
		sqlalchemy-erd app.models:Base \
		--format html \
		--output /tmp/erd.html
	cd .. && $(COMPOSE) cp backend:/tmp/erd.html postgresql/erd/erd.html
	@echo "ERD generated: postgresql/erd/erd.html"



.PHONY: current upgrade downgrade revision history dump restore erd
