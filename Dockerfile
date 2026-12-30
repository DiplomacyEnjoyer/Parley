# Parley web client, with the villa.
#   docker build -t parley .
#   docker run -p 5080:5080 -v parley-data:/data parley
# The build downloads the classic board and other third-party maps itself
# (scripts/fetch-reference-maps.sh); they end up in the image, so do not publish the image
# (see THIRD_PARTY.md). If the classic board cannot be downloaded the build stops, so a host keeps
# running the previous version instead of one without the board.
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip python3-setuptools python3-wheel && rm -rf /var/lib/apt/lists/*
COPY . .
RUN dotnet publish web/Parley.Web -c Release -o /app
RUN [ -f maps-local/standard.pmap ] || ./scripts/fetch-reference-maps.sh || true
RUN [ -f maps-local/standard.pmap ] || { echo "The classic board could not be downloaded; build again"; exit 1; }
RUN mkdir -p maps-local /app/maps-local && cp -r maps-local/. /app/maps-local/
# the gramophone's records (scripts/fetch-music.sh); they are real recordings under CC0, about 1.1 GB. If archive.org is down the build goes on without them, and the gramophone stays quiet.
RUN ./scripts/fetch-music.sh /app/wwwroot/villa/music/files || true
# the demo, which plays alone in the browser (scripts/build-demo.sh)
RUN ./scripts/build-demo.sh /app/wwwroot/demo

FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /app
COPY --from=build /app .
COPY maps ./maps
# Game.RepoRoot() looks for these two markers to find the maps folders
COPY PLAN.md ./PLAN.md
RUN mkdir engine
# saved games; put a lasting disk here. Runs as root because hosts mount that disk owned by root.
ENV PARLEY_DATA=/data
EXPOSE 5080
ENTRYPOINT ["dotnet", "Parley.Web.dll"]
