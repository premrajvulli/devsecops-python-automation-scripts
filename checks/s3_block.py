from shared import require, run


def check(data):
    """Require all four S3 public access block settings on a bucket."""
    cfg = data["PublicAccessBlockConfiguration"]
    require(isinstance(cfg, dict))
    for flag in (
        "BlockPublicAcls",
        "IgnorePublicAcls",
        "BlockPublicPolicy",
        "RestrictPublicBuckets",
    ):
        if cfg.get(flag) is not True:
            yield f"Enable {flag} or document the exception"


if __name__ == "__main__":
    run(check)
