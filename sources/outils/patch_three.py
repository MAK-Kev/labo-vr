# Adapte three.js au casque, toujours a partir du fichier d'origine (three.origine.js) :
#  1. la couche de projection n'emporte plus de profondeur : le lissage des contours se fait alors dans la memoire rapide du casque
#     (WEBGL_multisampled_render_to_texture) au lieu de passer par la memoire centrale. C'est la cause des saccades en casque seul.
#  2. resolution et lissage changent pendant la visite, sans sortir de la VR (refaireProjection)
#  3. les couches ne servent que dans le navigateur du casque, jamais sur PC
import os,sys
R=os.path.dirname(os.path.abspath(__file__)); f=R+'/node_modules/three/build/three.module.js'; s=open(R+'/three.origine.js').read()
def rem(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rem("const supportsLayers = supportsGlBinding && 'createProjectionLayer' in XRWebGLBinding.prototype;",
    "const supportsLayers = supportsGlBinding && 'createProjectionLayer' in XRWebGLBinding.prototype && scope.couches === true && ( ! session.enabledFeatures || session.enabledFeatures.includes( 'layers' ) );")
rem('''						depthFormat: glDepthFormat,
						scaleFactor: framebufferScaleFactor''','''						depthFormat: 0,
						scaleFactor: framebufferScaleFactor''')
rem("glProjLayer = glBinding.createProjectionLayer( projectionlayerInit );","try { glProjLayer = glBinding.createProjectionLayer( projectionlayerInit ); } catch ( e ) { projectionlayerInit.depthFormat = glDepthFormat; glProjLayer = glBinding.createProjectionLayer( projectionlayerInit ); }")
rem('''							samples: attributes.antialias ? 4 : 0,
							resolveDepthBuffer: ( glProjLayer.ignoreDepthValues === false ),
							resolveStencilBuffer: ( glProjLayer.ignoreDepthValues === false )''','''							samples: scope.lissage ?? ( attributes.antialias ? 4 : 0 ),
							resolveDepthBuffer: false,
							resolveStencilBuffer: false''')
A='''		/**
		 * Returns the environment blend mode from the current XR session.'''
rem(A,'''		// [atelier-vr] recree la couche de projection a une autre echelle ou avec un autre lissage, en pleine session
		this.refaireProjection = function ( echelle, lissage = this.lissage ?? 4 ) {

			if ( session === null || glProjLayer === null || newRenderTarget === null ) return false;

			const attributes = gl.getContextAttributes(), ancienne = glProjLayer, cible = newRenderTarget, d = cible.depthTexture;
			const nouvelle = glBinding.createProjectionLayer( { colorFormat: gl.RGBA8, depthFormat: 0, scaleFactor: echelle } );
			const l = nouvelle.textureWidth, h = nouvelle.textureHeight;

			framebufferScaleFactor = echelle;
			this.lissage = lissage;
			newRenderTarget = new WebGLRenderTarget( l, h, {
				format: RGBAFormat, type: UnsignedByteType,
				depthTexture: d ? new DepthTexture( l, h, d.type, undefined, undefined, undefined, undefined, undefined, undefined, d.format ) : null,
				stencilBuffer: attributes.stencil, colorSpace: renderer.outputColorSpace, samples: lissage, resolveDepthBuffer: false, resolveStencilBuffer: false
			} );
			newRenderTarget.isXRRenderTarget = true;
			glProjLayer = nouvelle;
			depthSensing.reset();
			this.setFoveation( foveation );
			session.updateRenderState( { layers: session.renderState.layers.filter( c => c !== ancienne ).concat( nouvelle ) } );
			setTimeout( () => {

				renderer.properties.get( cible.texture ).__webglTexture = undefined; // cette texture appartient au casque
				cible.dispose();
				try { ancienne.destroy(); } catch ( e ) {}

			}, 400 );
			return true;

		};

'''+A)
if open(f).read()!=s: open(f,'w').write(s); print('three.js adapte')
else: print('three.js deja adapte')
