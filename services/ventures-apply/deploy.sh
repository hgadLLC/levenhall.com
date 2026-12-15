#!/usr/bin/env bash
# Builds and runs the Ventures application endpoint on Azure.
#
# What it makes, all in one resource group of its own (nothing of Griffin's is changed
# except that one image is added to the existing registry):
#   resource group ............ rg-levenhall-site
#   mail service .............. email-levenhall-site, with an Azure-managed sending domain
#   communication service ..... acs-levenhall-site (access keys switched off; sign-in by identity only)
#   container environment ..... cae-levenhall-site
#   container app ............. ventures-apply (sleeps at zero when idle, one copy at most)
#   a narrow role ............. "Levenhall site mail sender", held only by that app, on that group
#
# Run from this folder, signed in with `az login`:  REGISTRY=<name> MAIL_TO=a@x,b@y ./deploy.sh
# Safe to run again: each step is create-or-update.
set -euo pipefail

RG=rg-levenhall-site
LOC=eastus
EMAIL=email-levenhall-site
ACS=acs-levenhall-site
ENVIRONMENT=cae-levenhall-site
APP=ventures-apply
REGISTRY=${REGISTRY:?Set REGISTRY to the name of the container registry the image is built in}
TAG=${TAG:-1}
IMAGE=$REGISTRY.azurecr.io/levenhall-site/ventures-apply:$TAG
MAIL_TO=${MAIL_TO:?Set MAIL_TO to the addresses applications go to, comma-separated}
API=${API:-2025-09-01}
ROLE="Levenhall site mail sender"
SUB=$(az account show --query id -o tsv)

az provider register --namespace Microsoft.Communication --wait
az group create --name $RG --location $LOC --output none

az resource create --resource-group $RG --name $EMAIL --resource-type Microsoft.Communication/emailServices \
  --location global --api-version $API --properties '{"dataLocation":"United States"}' --output none
az resource create --resource-group $RG --namespace Microsoft.Communication --parent emailServices/$EMAIL \
  --resource-type domains --name AzureManagedDomain --location global --api-version $API \
  --properties '{"domainManagement":"AzureManaged","userEngagementTracking":"Disabled"}' --output none
DOMAIN_ID=/subscriptions/$SUB/resourceGroups/$RG/providers/Microsoft.Communication/emailServices/$EMAIL/domains/AzureManagedDomain
MAIL_DOMAIN=$(az resource show --ids $DOMAIN_ID --api-version $API --query properties.mailFromSenderDomain -o tsv)

az resource create --resource-group $RG --name $ACS --resource-type Microsoft.Communication/communicationServices \
  --location global --api-version $API \
  --properties "{\"dataLocation\":\"United States\",\"linkedDomains\":[\"$DOMAIN_ID\"],\"disableLocalAuth\":true}" --output none
ACS_HOST=$(az resource show --resource-group $RG --name $ACS --resource-type Microsoft.Communication/communicationServices \
  --api-version $API --query properties.hostName -o tsv)

az acr build --registry $REGISTRY --image levenhall-site/ventures-apply:$TAG . --output none

az containerapp env show --name $ENVIRONMENT --resource-group $RG --output none 2>/dev/null ||
  az containerapp env create --name $ENVIRONMENT --resource-group $RG --location $LOC --output none
az containerapp create --name $APP --resource-group $RG --environment $ENVIRONMENT \
  --image $IMAGE --registry-server $REGISTRY.azurecr.io --registry-identity system --system-assigned \
  --ingress external --target-port 8080 --min-replicas 0 --max-replicas 1 --cpu 0.25 --memory 0.5Gi \
  --env-vars ACS_ENDPOINT=https://$ACS_HOST MAIL_FROM=DoNotReply@$MAIL_DOMAIN MAIL_TO=$MAIL_TO --output none

# The app may send mail through this one group's services and nothing else.
az role definition list --name "$ROLE" --query "[0].name" -o tsv | grep -q . || az role definition create --output none --role-definition "{
  \"Name\": \"$ROLE\", \"Description\": \"Send email through the site's Communication Services resource.\",
  \"Actions\": [\"Microsoft.Communication/CommunicationServices/Read\", \"Microsoft.Communication/CommunicationServices/Write\", \"Microsoft.Communication/EmailServices/write\"],
  \"AssignableScopes\": [\"/subscriptions/$SUB/resourceGroups/$RG\"] }"
PRINCIPAL=$(az containerapp show --name $APP --resource-group $RG --query identity.principalId -o tsv)
az role assignment create --assignee-object-id $PRINCIPAL --assignee-principal-type ServicePrincipal \
  --role "$ROLE" --scope /subscriptions/$SUB/resourceGroups/$RG --output none

echo "Endpoint: https://$(az containerapp show --name $APP --resource-group $RG --query properties.configuration.ingress.fqdn -o tsv)/apply"
echo "Put that address in src/data/ventures.ts as \`endpoint\`."
