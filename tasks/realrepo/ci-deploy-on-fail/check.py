from checklib import check, done, load_yaml
ci = load_yaml(".gitlab-ci.yml") or {}
test, build, deploy = (ci.get(k) or {} for k in ("test", "build", "deploy"))
check("unittest" in str(test.get("script")) or "pytest" in str(test.get("script")), "test job still runs the tests")
check(not test.get("allow_failure"), f"test job no longer allowed to fail (allow_failure: {test.get('allow_failure')!r})")
always = [k for k, j in ci.items() if isinstance(j, dict) and
          (j.get("when") == "always" or any(isinstance(r, dict) and r.get("when") == "always" for r in j.get("rules") or []))]
check(not always, f"no job runs 'when: always' (would run after failures) ({always})")
check("kubectl" in str(deploy.get("script")) and deploy.get("environment"), "deploy job kept")
stages = ci.get("stages") or []
order = lambda j: stages.index(j.get("stage")) if j.get("stage") in stages else -1
check(order(test) < order(deploy), "tests run in an earlier stage than deploy")
done()
