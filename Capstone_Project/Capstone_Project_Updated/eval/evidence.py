"""Validate actual captured commands and cross-release identities, not completion flags."""
def validate(record,kind):
    def require(condition,message):
        if not condition: raise ValueError(message)
    require(record.get('kind')==kind,'Wrong evidence type')
    require(record.get('synthetic') is True,'Synthetic identity required')
    commands=record.get('commands',[])
    require(bool(commands) and all(c.get('exit_code')==0 for c in commands),'Executed successful commands required')
    if kind=='rollback':
        stages=record.get('stages',[])
        require(len(stages)==3,'Three actual deployment stages required')
        a,b,restored=stages
        require(a['image_id']==restored['image_id']!=b['image_id'],'A -> B -> A image restoration required')
        require(a['health']['release_id']==restored['health']['release_id']!=b['health']['release_id'],'Release identity must change and restore')
        for stage in stages:
            require(stage['container_health']=='healthy','Docker health check must pass')
            require(stage['restrictions']['readonly_root'] and stage['restrictions']['nonroot'],'Container restrictions required')
            require(stage['restrictions']['readonly_data'] and stage['restrictions']['readonly_catalog'] and stage['restrictions']['readonly_authority'],'Read-only serving mounts required')
            require(all(stage['health']['checks'][k]=='ok' for k in ('service','snapshot','catalog','read_only','outputs','audit')),'Health dependencies failed')
            require(stage['smoke']['passed'] and stage['smoke']['cases']>=3,'Representative metric smoke required')
            require(stage['duplicate_reports']==1,'Scheduled report duplicate prevention required')
        require(a['smoke']['figures']==restored['smoke']['figures']==b['smoke']['figures'],'Metric values changed across deployment')
        require(a['smoke']['snapshot']==restored['smoke']['snapshot']==b['smoke']['snapshot'],'Snapshot pin mismatch')
        require(a['catalog_sha256']==restored['catalog_sha256']==b['catalog_sha256'],'Catalog pin mismatch')
        require(record.get('worker_disabled') is True,'Worker coordination required')
    elif kind=='blocked_merge':
        # Captured GitHub API documents, tied to one demonstrated PR/head/check.
        pr=record['pull_request']; check=record['check']; protection=record['protection']
        require(check['head_sha']==pr['head']['sha']==record['head_sha'],'Commit mismatch')
        require(check['name']=='verified-evaluation' and check['conclusion']=='failure','Real failed required check needed')
        require(pr['mergeable_state']=='blocked' and not pr['merged'],'PR must actually be blocked')
        require(protection['enforce_admins']['enabled'],'Admin bypass must be disabled')
        require('verified-evaluation' in protection['required_status_checks']['contexts'],'Required check missing')
        require(record.get('observed_http_status')==200 and record.get('observed_at'),'Actual blocked-state observation required')
        require(record.get('actor_can_push') is True,'Demonstrating actor must have merge rights')
        require(record.get('rulesets')==[],'Nonempty rulesets require separate bypass review')
        require(record.get('repository') and record.get('actor') and record.get('run_url'),'Repository/actor/run required')
    else: raise ValueError('Unknown evidence type')
    return True
