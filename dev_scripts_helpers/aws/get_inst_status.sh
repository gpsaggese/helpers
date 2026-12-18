#!/bin/bash -e
aws ec2 describe-instance-status \
  --instance-ids $HELPERS_INST_ID \
  --output text
