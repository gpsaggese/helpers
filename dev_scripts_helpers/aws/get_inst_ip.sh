#!/bin/bash -e
aws ec2 describe-instances \
  --instance-ids $HELPERS_INST_ID \
  --query "Reservations[*].Instances[*].PublicIpAddress" \
  --output=text
