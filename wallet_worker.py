import time
from sqlalchemy import text
from app import app, db

# Session-level advisory lock prevents overlapping deploys from running two pollers.
while True:
    with app.app_context():
        try:
            if db.engine.dialect.name != 'postgresql':
                raise RuntimeError('Wallet worker requires PostgreSQL')
            with db.engine.connect() as lock:
                acquired = lock.execute(text('SELECT pg_try_advisory_lock(12710042)')).scalar()
                lock.commit()
                if acquired:
                    try:
                        result = app.test_cli_runner().invoke(args=['reconcile-wallet'])
                        if result.exit_code:
                            app.logger.error('Wallet reconciliation failed: %s', type(result.exception).__name__)
                    finally:
                        lock.execute(text('SELECT pg_advisory_unlock(12710042)'))
                        lock.commit()
        except Exception:
            app.logger.exception('Wallet reconciliation failed')
    time.sleep(60)
