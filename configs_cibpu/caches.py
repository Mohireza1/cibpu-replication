import m5
from m5.objects import Cache

class L1Cache(Cache):
    assoc = 8
    tag_latency = 1
    data_latency = 1
    response_latency = 1
    mshrs = 16
    tgts_per_mshr = 20

class L1ICache(L1Cache):
    size = '32kB'

class L1DCache(L1Cache):
    size = '32kB'

class L2Cache(Cache):
    size = '1MB'
    assoc = 16
    tag_latency = 10
    data_latency = 10
    response_latency = 1
    mshrs = 20
    tgts_per_mshr = 12

class L3Cache(Cache):
    size = '4MB'
    assoc = 32
    tag_latency = 20
    data_latency = 20
    response_latency = 1
    mshrs = 20
    tgts_per_mshr = 12
