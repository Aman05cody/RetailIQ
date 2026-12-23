from alembic import context
from db import m,engine_for
if context.is_offline_mode():
    from db import database_url
    context.configure(url=database_url(),target_metadata=m,literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
else:
    with engine_for().connect() as conn:
        context.configure(connection=conn,target_metadata=m)
        with context.begin_transaction(): context.run_migrations()
