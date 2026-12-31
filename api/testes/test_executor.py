import executor


def test_ambiente_do_aluno_nasce_trancado():
    c = executor.configuracao(0)
    h = c["HostConfig"]
    assert h["NetworkMode"] == "none"
    assert h["ReadonlyRootfs"] and h["CapDrop"] == ["ALL"]
    assert "no-new-privileges:true" in h["SecurityOpt"]
    assert h["Memory"] == h["MemorySwap"] > 0 and h["PidsLimit"] and h["NanoCpus"]
    assert not h.get("Privileged") and not h.get("Binds") and "SYS_ADMIN" not in h["CapAdd"]


def test_id_de_sessao_nao_aceita_outro_conteiner():
    assert not executor.ID_VALIDO.match("../../mylabs-api-1")
    assert executor.ID_VALIDO.match("0" * 32)
