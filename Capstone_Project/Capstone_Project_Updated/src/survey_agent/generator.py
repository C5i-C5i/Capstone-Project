"""Seeded fictional survey generation into a newly published SQLite snapshot."""

from datetime import timedelta
import hashlib
import os
from pathlib import Path
import random
import sqlite3
import tempfile

from .core import canonical, month_shift, stamp, utc

DDL = """
PRAGMA foreign_keys=ON;
CREATE TABLE participants(participant_id INTEGER PRIMARY KEY CHECK(participant_id>0), synthetic_label TEXT NOT NULL UNIQUE);
CREATE TABLE surveys(survey_id INTEGER PRIMARY KEY CHECK(survey_id>0), synthetic_label TEXT NOT NULL UNIQUE);
CREATE TABLE regions(region_code TEXT PRIMARY KEY CHECK(region_code IN('north','south','east','west')));
CREATE TABLE questions(question_id INTEGER PRIMARY KEY, survey_id INTEGER NOT NULL REFERENCES surveys,
 item_key TEXT NOT NULL CHECK(item_key IN('satisfaction','clarity','recommendation')), UNIQUE(survey_id,item_key));
CREATE TABLE invitations(invitation_id INTEGER PRIMARY KEY, participant_id INTEGER NOT NULL REFERENCES participants,
 survey_id INTEGER NOT NULL REFERENCES surveys, region_code TEXT NOT NULL REFERENCES regions, invited_at TEXT NOT NULL,
 eligible INTEGER NOT NULL CHECK(eligible IN(0,1)), UNIQUE(participant_id,survey_id));
CREATE TABLE responses(response_id INTEGER PRIMARY KEY, invitation_id INTEGER NOT NULL UNIQUE REFERENCES invitations,
 status TEXT NOT NULL CHECK(status IN('partial','completed')), started_at TEXT NOT NULL, completed_at TEXT,
 CHECK((status='partial' AND completed_at IS NULL) OR (status='completed' AND completed_at IS NOT NULL AND started_at<=completed_at)));
CREATE TABLE answers(answer_id INTEGER PRIMARY KEY, response_id INTEGER NOT NULL REFERENCES responses,
 question_id INTEGER NOT NULL REFERENCES questions, score INTEGER CHECK(score IS NULL OR (typeof(score)='integer' AND score BETWEEN 1 AND 5)), UNIQUE(response_id,question_id));
CREATE TRIGGER answers_survey_insert BEFORE INSERT ON answers WHEN
 (SELECT q.survey_id FROM questions q WHERE q.question_id=NEW.question_id) !=
 (SELECT i.survey_id FROM responses r JOIN invitations i ON i.invitation_id=r.invitation_id WHERE r.response_id=NEW.response_id)
 BEGIN SELECT RAISE(ABORT,'cross-survey answer'); END;
CREATE TRIGGER answers_survey_update BEFORE UPDATE ON answers WHEN
 (SELECT q.survey_id FROM questions q WHERE q.question_id=NEW.question_id) !=
 (SELECT i.survey_id FROM responses r JOIN invitations i ON i.invitation_id=r.invitation_id WHERE r.response_id=NEW.response_id)
 BEGIN SELECT RAISE(ABORT,'cross-survey answer'); END;
CREATE TABLE dataset_metadata(synthetic INTEGER NOT NULL CHECK(synthetic=1), schema_version INTEGER NOT NULL,
 generator_version INTEGER NOT NULL, seed INTEGER NOT NULL, reference_date TEXT NOT NULL,
 coverage_start TEXT NOT NULL, coverage_end TEXT NOT NULL, snapshot_as_of TEXT NOT NULL, logical_content_sha256 TEXT NOT NULL);
CREATE INDEX invitations_scope ON invitations(survey_id,invited_at,region_code,eligible);
"""


def logical_digest(connection):
    """Hash table/column names and PK-sorted content, excluding the digest itself."""
    names = sorted(r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))
    tables = []
    for name in names:
        if not name.replace("_", "").isalnum():
            raise ValueError("Unexpected schema identifier")
        columns = [r[1] for r in connection.execute(f'PRAGMA table_info("{name}")') if r[1] != "logical_content_sha256"]
        quoted = ",".join('"' + c + '"' for c in columns)
        rows = [list(row) for row in connection.execute(f'SELECT {quoted} FROM "{name}" ORDER BY 1')]
        tables.append({"name": name, "columns": columns, "rows": rows})
    return hashlib.sha256(canonical({"tables": tables})).hexdigest()


def generate(output_path, seed=42, reference_date="2026-10-01"):
    if type(seed) is not int:
        raise ValueError("Seed must be an integer")
    end = utc(reference_date + "T00:00:00Z")
    if end.day != 1:
        raise ValueError("Reference date must be the first day of a month")
    start = month_shift(end, -9)
    output = Path(output_path).resolve()
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".candidate-", suffix=".sqlite", dir=output.parent)
    os.close(fd)
    candidate = Path(name)
    rng = random.Random(seed)
    connection = None
    try:
        connection = sqlite3.connect(candidate)
        connection.executescript(DDL)
        connection.executemany("INSERT INTO participants VALUES (?,?)", [(p, f"Synthetic Participant {p:04d}") for p in range(1,801)])
        connection.executemany("INSERT INTO surveys VALUES (?,?)", [(s, f"Synthetic Survey {s:02d}") for s in range(1,9)])
        regions = ("north", "south", "east", "west")
        connection.executemany("INSERT INTO regions VALUES (?)", [(r,) for r in regions])
        connection.executemany("INSERT INTO questions VALUES (?,?,?)", [(s*10+j,s,item) for s in range(1,9) for j,item in enumerate(("satisfaction","clarity","recommendation"))])
        invitations = []
        seconds = int((end-start).total_seconds())
        for participant in range(1,801):
            for slot in range(3):
                iid = len(invitations)+1
                survey = ((participant-1)*3+slot)%8+1
                invited = start + timedelta(seconds=rng.randrange(seconds))
                if iid == 1: invited = start
                if iid == 2: invited = end-timedelta(seconds=1)
                invitations.append((iid,participant,survey,regions[rng.randrange(4)],stamp(invited),int(iid%9 != 0)))
        connection.executemany("INSERT INTO invitations VALUES (?,?,?,?,?,?)", invitations)
        chosen = list(invitations); rng.shuffle(chosen)
        answers = []
        for index, invitation in enumerate(chosen[:1800],1):
            invited = utc(invitation[4]); completed = index<=1200
            began = min(end, invited+timedelta(seconds=rng.randrange(3600)))
            finished = min(end,began+timedelta(seconds=rng.randrange(1,172801))) if completed else None
            # An observed cohort/segment with eligible invitations but no in-period completions.
            if completed and invitation[3]=="west" and invited.month==start.month:
                finished=max(finished,month_shift(start,1))
            connection.execute("INSERT INTO responses VALUES (?,?,?,?,?)",(index,invitation[0],"completed" if completed else "partial",stamp(began),stamp(finished) if finished else None))
            for item in range(3 if completed else 2):
                if item==0 and index%29==0: continue
                score = None if item==0 and index%17==0 else rng.randint(1,5)
                answers.append((len(answers)+1,index,invitation[2]*10+item,score))
        connection.executemany("INSERT INTO answers VALUES (?,?,?,?)",answers)
        connection.execute("INSERT INTO dataset_metadata VALUES (1,1,1,?,?,?,?,?,?)",(seed,reference_date,stamp(start),stamp(end),stamp(end),""))
        if connection.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("Invalid generated relationships")
        for table in ("participants","invitations","responses","answers"):
            if connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]<500:
                raise ValueError("Insufficient main-table rows")
        content_hash=logical_digest(connection)
        connection.execute("UPDATE dataset_metadata SET logical_content_sha256=?",(content_hash,))
        connection.commit(); connection.close(); connection=None
        # Exclusive publication cannot replace an existing/active snapshot, even in a race.
        os.link(candidate,output)
        return {"database_path":str(output),"logical_content_sha256":content_hash,
                "file_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"synthetic":True}
    finally:
        if connection is not None: connection.close()
        candidate.unlink(missing_ok=True)


if __name__ == "__main__":
    import argparse
    import json
    parser=argparse.ArgumentParser(description="Generate a new synthetic SQLite snapshot")
    parser.add_argument("output_path"); parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--reference-date",default="2026-10-01")
    args=parser.parse_args()
    print(json.dumps(generate(args.output_path,args.seed,args.reference_date),indent=2))
