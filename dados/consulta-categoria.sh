#!/bin/bash
# uso: q.sh locale categoryId offset size
loc=$1; cat=$2; off=${3:-0}; size=${4:-24}
vars=$(printf '{"id":"%s","pageArgs":{"size":%s,"offset":%s},"sortBy":{"name":"productReleaseDate","isAscending":false},"filterBy":[],"facetOptions":[]}' "$cat" "$size" "$off")
ext='{"persistedQuery":{"version":1,"sha256Hash":"4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"}}'
curl -s --max-time 30 -G "https://web.np.playstation.com/api/graphql/v1/op" \
  --data-urlencode "operationName=categoryGridRetrieve" \
  --data-urlencode "variables=$vars" --data-urlencode "extensions=$ext" \
  -H "x-psn-store-locale-override: $loc" -H "content-type: application/json"
