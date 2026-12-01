"""Descoberta ONVIF por WS-Discovery.

A descoberta encontra dispositivos compatíveis na rede local. A obtenção do
perfil e da URL RTSP autenticada será adicionada em uma etapa futura.
"""


def discover_onvif(timeout: int = 5):
    try:
        from wsdiscovery.discovery import ThreadedWSDiscovery
        from wsdiscovery import QName
    except ImportError as exc:
        raise RuntimeError(
            "Dependência WS-Discovery ausente. Instale os requisitos do projeto."
        ) from exc

    discovery = ThreadedWSDiscovery()
    discovery.start()
    try:
        services = discovery.searchServices(
            types=[
                QName(
                    "http://www.onvif.org/ver10/network/wsdl",
                    "NetworkVideoTransmitter",
                )
            ],
            timeout=timeout,
        )
        found = []
        for service in services:
            xaddrs = service.getXAddrs() or []
            found.append(
                {
                    "name": "Dispositivo ONVIF",
                    "address": xaddrs[0] if xaddrs else "Endereço não informado",
                    "xaddrs": xaddrs,
                }
            )
        return found
    finally:
        discovery.stop()
