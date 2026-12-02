"""Run the final candidate's existing SQL and HTTP checks on disposable local data."""
import argparse
import contextlib
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

SOURCE = Path(__file__).resolve().parents[2]
BACKEND = SOURCE / "src/backend"
BASELINE = "e12f0dfe4097c2b42844c38450d0bc030ed39005"


def stop_child(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(10)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upgrade", action="store_true", help="Rehearse the complete migration chain twice from the pre-integration schema")
    args = parser.parse_args()
    os.umask(0o077)
    if os.geteuid() == 0:
        raise SystemExit("Run as an unprivileged user, never root.")
    binaries = {name: shutil.which(name) for name in ("initdb", "postgres", "pg_isready", "psql", "postgrest", "git")}
    if not all(binaries.values()):
        raise SystemExit("Required tools on PATH: initdb, postgres, pg_isready, psql, postgrest, git")
    assert not (BACKEND / ".env").exists(), "Use the isolated checkout without credentials."
    with contextlib.ExitStack() as clean:
        tmp = Path(clean.enter_context(tempfile.TemporaryDirectory(prefix="wm-final-", dir="/tmp")))
        log = clean.enter_context((tmp / "trial.log").open("w+"))
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C", "TZ": "UTC",
               "NO_PROXY": "*", "no_proxy": "*", "PYTHONDONTWRITEBYTECODE": "1"}

        def show_failure():
            log.flush()
            log.seek(0)
            print("\n".join(log.read().splitlines()[-45:]), file=sys.stderr)

        def run(args, **kwargs):
            result = subprocess.run([str(a) for a in args], env=env, stdout=log, stderr=log, **kwargs)
            if result.returncode:
                show_failure()
                raise RuntimeError("Disposable database check failed; only synthetic fixture data was used.")

        def start(args, child_env):
            child = subprocess.Popen([str(a) for a in args], env=child_env, stdout=log, stderr=log)
            clean.callback(stop_child, child)
            return child

        def wait(check, process, description):
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline and process.poll() is None:
                if check():
                    return
                time.sleep(0.15)
            show_failure()
            raise RuntimeError(f"{description} did not start within the bounded deadline")

        db = tmp / "database"
        run([binaries["initdb"], "-D", db, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"])
        postgres = start([binaries["postgres"], "-D", db, "-k", tmp, "-c", "listen_addresses=", "-c", "unix_socket_permissions=0700"], env)
        wait(lambda: subprocess.run([binaries["pg_isready"], "-q", "-h", tmp, "-U", "postgres"], env=env).returncode == 0, postgres, "PostgreSQL")
        sql = [binaries["psql"], "-X", "-q", "-v", "ON_ERROR_STOP=1", "-h", tmp, "-U", "postgres", "-d", "postgres"]
        run([*sql, "-c", "CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS; CREATE ROLE final_gateway LOGIN NOINHERIT; GRANT anon,service_role TO final_gateway; ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role; ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO service_role;"])
        if args.upgrade:
            baseline = tmp / "baseline.sql"
            baseline.write_bytes(subprocess.check_output([binaries["git"], "show", BASELINE + ":src/backend/db/schema.sql"], cwd=SOURCE))
            run([*sql, "-f", baseline])
            run([*sql, "-f", BACKEND / "tests/db/role_preview_fixture.sql"])

            def query(statement):
                return subprocess.check_output([str(a) for a in [*sql, "-A", "-t", "-c", statement]], env=env, stderr=log).decode().strip()

            tables = query("select tablename from pg_tables where schemaname='public' order by tablename").splitlines()
            original_columns = {}
            for table in tables:
                literal = "'" + table.replace("'", "''") + "'"
                names = query("select column_name from information_schema.columns where table_schema='public' and table_name=" + literal + " order by ordinal_position").splitlines()
                original_columns[table] = ','.join('"' + name.replace('"', '""') + '"' for name in names)

            def snapshots():
                values = {}
                for table in tables:
                    quoted = '"' + table.replace('"', '""') + '"'
                    values[table] = query("select md5(coalesce(string_agg(to_jsonb(t)::text, ',' order by to_jsonb(t)::text), '')) from (select " + original_columns[table] + " from public." + quoted + ") t")
                return values

            before = snapshots()
            migrations = ["20261005_instructor_mentor_roles.sql", "20261111_clerk_role_sessions.sql",
                          "20261111_instructor_phase_control.sql", "20261125_invite_revoke_reason.sql",
                          "20261111_capstone_milestone_feedback.sql"]
            for iteration in (1, 2):
                for migration in migrations:
                    run([*sql, "-f", BACKEND / "db/migrations" / migration])
                assert snapshots() == before, "A preexisting table changed during migration."
                print(f"PASS full migration chain iteration {iteration}; all {len(tables)} original table contents preserved", flush=True)
        else:
            run([*sql, "-f", BACKEND / "db/schema.sql"])
        for test in ["tests/db/instructor_mentor_roles.sql", "tests/db/clerk_role_sessions.sql", "tests/milestone_feedback_trial.sql"]:
            run([*sql, "-f", BACKEND / test])
            print(f"PASS SQL {test}", flush=True)
        for fixture in ["tests/db/role_preview_fixture.sql", "tests/db/workspace_workflow_fixture.sql"]:
            run([*sql, "-f", BACKEND / fixture])
        with socket.socket() as port_socket:
            port_socket.bind(("127.0.0.1", 0))
            port = port_socket.getsockname()[1]
        rest_env = dict(env,
                        PGRST_DB_URI=f"postgresql:///postgres?host={tmp}&user=final_gateway",
                        PGRST_SERVER_HOST="127.0.0.1", PGRST_SERVER_PORT=str(port),
                        PGRST_DB_ANON_ROLE="anon", PGRST_DB_SCHEMAS="public",
                        PGRST_JWT_SECRET="watmatch-role-tests-only-not-a-production-secret-12345")
        if sys.platform == "darwin":
            rest_env["DYLD_LIBRARY_PATH"] = str(Path(binaries["postgres"]).resolve().parents[1] / "lib")
        rest = start([binaries["postgrest"]], rest_env)
        local_http = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def ready():
            try:
                with local_http.open(f"http://127.0.0.1:{port}/", timeout=1) as response:
                    return response.status == 200
            except OSError:
                return False

        wait(ready, rest, "PostgREST")
        env["WATMATCH_TEST_POSTGREST_PORT"] = str(port)
        for test in ["tests/role_http_acceptance.py", "tests/workspace_workflow_acceptance.py"]:
            run([sys.executable, "-B", test], cwd=BACKEND)
            print(f"PASS HTTP/SQL {test}", flush=True)
    print("PASS temporary PostgreSQL and PostgREST stopped and disposable files removed.", flush=True)


if __name__ == "__main__":
    main()
