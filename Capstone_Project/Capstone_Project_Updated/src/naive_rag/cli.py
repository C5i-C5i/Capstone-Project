"""Explicit local operations for the synthetic corpus."""
import argparse
import json
from .configuration import from_environment
from .loading import seed_corpus,review_corpus
from .indexing import ingest
from .service import ask

def main(root,argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('seed');commands.add_parser('ingest')
    review=commands.add_parser('review');review.add_argument('--reviewer',required=True);review.add_argument('--confirm-synthetic',action='store_true')
    question=commands.add_parser('ask');question.add_argument('question')
    args=parser.parse_args(argv)
    try:
        settings=from_environment(root)
        if args.command=='seed':result={'created':seed_corpus(settings.corpus_dir)}
        elif args.command=='review':result=review_corpus(settings.corpus_dir,args.reviewer,confirmed=args.confirm_synthetic)
        elif args.command=='ingest':result=ingest(settings)
        else:result=ask(args.question,settings,trace_path=settings.root/'data/runtime/naive-trace.jsonl')
        print(json.dumps(result,ensure_ascii=True,indent=2,default=str))
        return 1 if isinstance(result,dict) and result.get('outcome')=='operational_error' else 0
    except Exception:
        print(json.dumps({'error':'Operation failed. Check private configuration, installed dependencies and synthetic provenance. No fallback was used.'}))
        return 1
