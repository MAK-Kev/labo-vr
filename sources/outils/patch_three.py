# Ajoute a three.js de quoi changer la resolution du casque pendant la visite, sans sortir de la VR
f='/home/claude/av/node_modules/three/build/three.module.js'; s=open(f).read()
A='''		/**
		 * Returns the environment blend mode from the current XR session.'''
M='''		// [atelier-vr] recree la couche de projection a une autre echelle, en pleine session
		this.refaireProjection = function ( echelle ) {

			if ( session === null || glProjLayer === null || newRenderTarget === null ) return false;

			const attributes = gl.getContextAttributes(), ancienne = glProjLayer, cible = newRenderTarget;
			const nouvelle = glBinding.createProjectionLayer( { colorFormat: gl.RGBA8, depthFormat: attributes.depth ? ( attributes.stencil ? gl.DEPTH24_STENCIL8 : gl.DEPTH_COMPONENT24 ) : null, scaleFactor: echelle } );
			const l = nouvelle.textureWidth, h = nouvelle.textureHeight, d = cible.depthTexture;

			framebufferScaleFactor = echelle;
			newRenderTarget = new WebGLRenderTarget( l, h, {
				format: RGBAFormat, type: UnsignedByteType,
				depthTexture: d ? new DepthTexture( l, h, d.type, undefined, undefined, undefined, undefined, undefined, undefined, d.format ) : null,
				stencilBuffer: attributes.stencil, colorSpace: renderer.outputColorSpace, samples: attributes.antialias ? 4 : 0,
				resolveDepthBuffer: ( nouvelle.ignoreDepthValues === false ), resolveStencilBuffer: ( nouvelle.ignoreDepthValues === false )
			} );
			newRenderTarget.isXRRenderTarget = true;
			glProjLayer = nouvelle;
			depthSensing.reset();
			this.setFoveation( foveation );
			session.updateRenderState( { layers: session.renderState.layers.filter( c => c !== ancienne ).concat( nouvelle ) } );
			setTimeout( () => { try { ancienne.destroy(); } catch ( e ) {} }, 400 );
			return true;

		};

'''
if 'refaireProjection' not in s:
    assert s.count(A)==1; s=s.replace(A,M+A); open(f,'w').write(s); print('three.js complete')
else: print('three.js deja complete')

# Chrome et Edge sur PC annoncent createProjectionLayer sans accorder 'layers' : le casque reste alors sur « Chargement »
s=open(f).read(); a="const supportsLayers = supportsGlBinding && 'createProjectionLayer' in XRWebGLBinding.prototype;"
if a in s:
    assert s.count(a)==1; s=s.replace(a,"const supportsLayers = supportsGlBinding && 'createProjectionLayer' in XRWebGLBinding.prototype && scope.couches === true && ( ! session.enabledFeatures || session.enabledFeatures.includes( 'layers' ) );"); open(f,'w').write(s); print('garde couches ajoutee')
