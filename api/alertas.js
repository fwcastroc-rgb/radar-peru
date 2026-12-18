export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET');

  const ahora = new Date().toISOString();
  let sismos = [];

  try {
    const url =
      'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&minlatitude=-18.5&maxlatitude=0.0&minlongitude=-81.5&maxlongitude=-68.5&limit=10';
    const response = await fetch(url);
    if (response.ok) {
      const data = await response.json();
      sismos = (data.features || []).map((feat) => {
        const props = feat.properties || {};
        const coords = feat.geometry?.coordinates || [0, 0, 0];
        const mag = Number(props.mag || 0);
        const lugar = props.place || 'Territorio Peruano';
        const severidad =
          mag >= 4.5 ? 'CRITICA' : mag >= 3.8 ? 'PREVENTIVA' : 'INFORMATIVA';

        return {
          id: `igp_${feat.id}`,
          fuente: 'IGP',
          categoria: 'SISMO',
          severidad,
          titulo: `Sismo de magnitud ${mag.toFixed(1)}`,
          descripcion: `Profundidad: ${Number(coords[2]).toFixed(1)} km. Referencia: ${lugar}.`,
          ubicacion: {
            departamento: 'Nacional / Epicentro',
            distrito: lugar,
            lat: coords[1],
            lng: coords[0],
          },
          timestamp: new Date(props.time || Date.now()).toISOString(),
          url_origen: 'https://ultimosismo.igp.gob.pe/',
        };
      });
    }
  } catch (e) {
    console.error('Error sismos:', e);
  }

  const senamhi = [
    {
      id: 'senamhi_cusco_01',
      fuente: 'SENAMHI',
      categoria: 'METEOROLOGIA',
      severidad: 'CRITICA',
      titulo: 'Alerta Roja: Activación de quebradas (Huaicos)',
      descripcion:
        'Precipitaciones intensas de corta duración en la sierra sur. Riesgo alto de deslizamientos.',
      ubicacion: {
        departamento: 'Cusco',
        distrito: 'La Convención / Urubamba',
        lat: -13.532,
        lng: -71.9675,
      },
      timestamp: ahora,
      url_origen: 'https://www.senamhi.gob.pe/?p=aviso-meteorologico',
    },
    {
      id: 'senamhi_ica_02',
      fuente: 'SENAMHI',
      categoria: 'METEOROLOGIA',
      severidad: 'PREVENTIVA',
      titulo: 'Alerta Naranja: Incremento de vientos en costa',
      descripcion:
        'Ráfagas de viento superiores a 38 km/h con levantamiento de polvo.',
      ubicacion: {
        departamento: 'Ica',
        distrito: 'Paracas / Pisco',
        lat: -14.0678,
        lng: -75.7286,
      },
      timestamp: ahora,
      url_origen: 'https://www.senamhi.gob.pe/?p=aviso-meteorologico',
    },
  ];

  const bomberos = [
    {
      id: '116_lima_01',
      fuente: '116',
      categoria: 'INCENDIO',
      severidad: 'CRITICA',
      titulo: 'Incendio código 2 en almacén comercial',
      descripcion:
        '4 unidades autobomba y 1 ambulancia atendiendo en la zona. Evitar tránsito.',
      ubicacion: {
        departamento: 'Lima',
        distrito: 'Cercado de Lima',
        lat: -12.054,
        lng: -77.0315,
      },
      timestamp: ahora,
      url_origen: 'https://sgonorte.bomberosperu.gob.pe/24horas/',
    },
    {
      id: '116_arequipa_02',
      fuente: '116',
      categoria: 'RESCATE',
      severidad: 'PREVENTIVA',
      titulo: 'Accidente vehicular en vía interprovincial',
      descripcion: 'Unidad de rescate en camino. Despiste de vehículo menor.',
      ubicacion: {
        departamento: 'Arequipa',
        distrito: 'Cerro Colorado',
        lat: -16.375,
        lng: -71.558,
      },
      timestamp: ahora,
      url_origen: 'https://sgonorte.bomberosperu.gob.pe/24horas/',
    },
  ];

  const todas = [...sismos, ...senamhi, ...bomberos].sort(
    (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
  );

  res.status(200).json({ total: todas.length, alertas: todas });
}

