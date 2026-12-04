/**-------------------------------------------------------------------------------------------------------------------
*
* @file       UnitTests_CamWeb_CFG.cpp
*
* @class      UNITTESTS_CAMWEB_CFG
* @brief      CamWeb unit tests: configuration (CAMWEB_CFG)
* @ingroup    TESTS
*
* @copyright  EndoraSoft. All rights reserved.
*
* @cond
* Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
* documentation files(the "Software"), to deal in the Software without restriction, including without limitation
* the rights to use, copy, modify, merge, publish, distribute, sublicense, and/ or sell copies of the Software,
* and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
*
* The above copyright notice and this permission notice shall be included in all copies or substantial portions of
* the Software.
*
* THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
* THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.IN NO EVENT SHALL THE
* AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
* TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
* SOFTWARE.
* @endcond
*
* --------------------------------------------------------------------------------------------------------------------*/
/*---- PRECOMPILATION INCLUDES ---------------------------------------------------------------------------------------*/

#include "GEN_Defines.h"


/*---- INCLUDES ------------------------------------------------------------------------------------------------------*/

#include "UnitTests_CamWeb_CFG.h"

#ifdef GOOGLETEST_ACTIVE
#include "gtest/gtest.h"
#endif

#include "XFactory.h"
#include "XFile.h"
#include "XBuffer.h"
#include "XDir.h"
#include "XPath.h"
#include "XPathsManager.h"

#include "CamWeb_CFG.h"


/*---- PRECOMPILATION INCLUDES ---------------------------------------------------------------------------------------*/

#include "GEN_Control.h"


/*---- GENERAL VARIABLE ----------------------------------------------------------------------------------------------*/


/*---- CLASS MEMBERS -------------------------------------------------------------------------------------------------*/


#ifdef GOOGLETEST_ACTIVE
namespace TEST_CAMWEB_CFG
{


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool GetRoot(XPATH& xpathroot)
* @brief      Gets the root path and checks that it contains Tests/UnitTests/assets. GEN keeps the deepest "assets" folder
*             above the executable: if Tests/UnitTests/assets disappeared, it would silently take camweb/assets and
*             the relative paths of these tests would point outside the repository.
* @ingroup    TESTS
*
* @param[out] xpathroot : root path.
*
* @return     bool : true if the root path contains Tests/UnitTests/assets.
*
* --------------------------------------------------------------------------------------------------------------------*/
static bool GetRoot(XPATH& xpathroot)
{
  if(!GEN_XPATHSMANAGER.GetPathOfSection(XPATHSMANAGERSECTIONTYPE_ROOT, xpathroot)) return false;

  XPATH xpathnormalized;

  xpathnormalized = xpathroot;
  xpathnormalized.Slash_Normalize();

  return (xpathnormalized.Find(UNITTESTS_CAMWEB_CFG_ROOT, false) != XSTRING_NOTFOUND);
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @class      CAMWEBCFGFIXTURE
* @brief      Fixture of the CAMWEB_CFG tests. CAMWEB_CFG is a singleton: TearDown() frees it even when an ASSERT ends
*             the test early, so a failure does not leak memory or leave a used instance to the next test.
* @ingroup    TESTS
*
* --------------------------------------------------------------------------------------------------------------------*/
class CAMWEBCFGFIXTURE : public ::testing::Test
{
  public:

    void SetUp() override
    {
      CAMWEB_CFG::DelInstance();
    }

    void TearDown() override
    {
      CAMWEB_CFG::DelInstance();
    }
};


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool ReadFile(XPATH& xpath, XBUFFER& content)
* @brief      Reads a whole file, read only.
* @ingroup    TESTS
*
* @param[in]  xpath   : path of the file.
* @param[out] content : bytes of the file.
*
* @return     bool : true if the file has been read.
*
* --------------------------------------------------------------------------------------------------------------------*/
static bool ReadFile(XPATH& xpath, XBUFFER& content)
{
  XFILE* xfile = GEN_XFACTORY.Create_File();
  if(!xfile) return false;

  bool status = xfile->Open(xpath, true);
  if(status)
    {
      XDWORD size = (XDWORD)xfile->GetSize();

      status = content.Resize(size);
      if(status && size) status = xfile->Read(content.Get(), size);

      xfile->Close();
    }

  GEN_XFACTORY.Delete_File(xfile);

  return status;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool LoadCopy(CAMWEB_CFG& cfg, XCHAR* relativepath)
* @brief      Loads into cfg a copy of an ini file. The copy is needed because XFILECFG::Load() opens the file for
*             writing and XFILEINI::Close() writes it back (and creates it if it does not exist): loading the
*             original would rewrite the repository files on every run.
* @ingroup    TESTS
*
* @param[in]  cfg          : configuration to load (DoVariableMapping + DoDefault + Load, like XFILECFG::Ini without
*                            the final Save).
* @param[in]  relativepath : path of the ini file, relative to the root (Tests/UnitTests/assets).
*
* @return     bool : true if the copy exists and has been loaded.
*
* --------------------------------------------------------------------------------------------------------------------*/
static bool LoadCopy(CAMWEB_CFG& cfg, XCHAR* relativepath)
{
  XPATH xpathroot;
  XPATH xpathsource;
  XPATH xpathdirtmp;
  XPATH xpathcopy;

  if(!GetRoot(xpathroot)) return false;          // never create anything outside Tests/UnitTests/assets

  XDIR* xdir = GEN_XFACTORY.Create_Dir();
  if(!xdir) return false;

  xpathsource = xpathroot;
  xpathsource.Slash_Add();
  xpathsource.Add(relativepath);

  xpathdirtmp = xpathroot;
  xpathdirtmp.Slash_Add();
  xpathdirtmp.Add(UNITTESTS_CAMWEB_CFG_DIRECTORYTMP);

  xpathcopy = xpathdirtmp;
  xpathcopy.Slash_Add();
  xpathcopy.Add(UNITTESTS_CAMWEB_CFG_NAMEFILETMP);

  // XDIR::Exist() only works with directories (opendir): Copy() already fails if the source does not exist.
  bool status = xdir->Make(xpathdirtmp);
  if(status) status = xdir->Copy(xpathsource, xpathcopy);
  if(status)
    {
      cfg.DoVariableMapping();
      cfg.DoDefault();
      status = cfg.Load(xpathcopy);
    }

  xdir->Delete(xpathdirtmp, true);
  GEN_XFACTORY.Delete_Dir(xdir);

  return status;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST_F(CAMWEBCFGFIXTURE, RootIsUnitTestsAssets)
* @brief      The tests work in Tests/UnitTests/assets and not in camweb/assets (see GetRoot).
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST_F(CAMWEBCFGFIXTURE, RootIsUnitTestsAssets)
{
  XPATH xpathroot;

  EXPECT_TRUE(GetRoot(xpathroot)) << "root path: " << xpathroot.Get();
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST_F(CAMWEBCFGFIXTURE, DefaultWebServerValues)
* @brief      Without an ini file (CAMWEB_CFG::DoDefault), the web server listens on port 8080, without
*             authentication and without password. Documents today's behaviour: the password fix will change it.
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST_F(CAMWEBCFGFIXTURE, DefaultWebServerValues)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  EXPECT_TRUE(cfg.DoVariableMapping());
  EXPECT_TRUE(cfg.DoDefault());

  EXPECT_EQ(8080, cfg.WebServer_GetPort());
  EXPECT_FALSE(cfg.WebServer_IsAuthenticatedAccess());
  EXPECT_TRUE(cfg.WebServer_GetPassword()->IsEmpty());
  EXPECT_TRUE(cfg.WebServer_GetLocalAddress()->IsEmpty());
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST_F(CAMWEBCFGFIXTURE, LoadsWebServerSection)
* @brief      CAMWEB_CFG reads the [webserver] section of an ini file (fixture with known values, none of them real).
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST_F(CAMWEBCFGFIXTURE, LoadsWebServerSection)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  ASSERT_TRUE(LoadCopy(cfg, UNITTESTS_CAMWEB_CFG_NAMEFILEWEBSERVER));

  EXPECT_EQ(9090, cfg.WebServer_GetPort());
  EXPECT_TRUE(cfg.WebServer_IsAuthenticatedAccess());
  EXPECT_EQ(0, cfg.WebServer_GetLocalAddress()->Compare(NL("127.0.0.1")));
  EXPECT_EQ(0, cfg.WebServer_GetPassword()->Compare(NL("contrasena_de_prueba")));
  EXPECT_EQ(0, cfg.WebServer_GetLogin()->Compare(NL("usuario_de_prueba")));
  #ifdef DIO_STREAMTLS_ACTIVE
  EXPECT_EQ(0, cfg.WebServer_GetPrivateKeyPassword()->Compare(NL("clave_de_prueba")));
  #endif
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST_F(CAMWEBCFGFIXTURE, LoadCopyKeepsOriginalAndCleansUp)
* @brief      LoadCopy() does not change the original ini file (GEN rewrites the file it loads) and deletes its
*             temporary directory.
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST_F(CAMWEBCFGFIXTURE, LoadCopyKeepsOriginalAndCleansUp)
{
  XPATH   xpathroot;
  XPATH   xpathoriginal;
  XPATH   xpathdirtmp;
  XBUFFER before;
  XBUFFER after;

  ASSERT_TRUE(GetRoot(xpathroot));

  xpathoriginal = xpathroot;
  xpathoriginal.Slash_Add();
  xpathoriginal.Add(UNITTESTS_CAMWEB_CFG_REPOSITORYINI);

  xpathdirtmp = xpathroot;
  xpathdirtmp.Slash_Add();
  xpathdirtmp.Add(UNITTESTS_CAMWEB_CFG_DIRECTORYTMP);

  ASSERT_TRUE(ReadFile(xpathoriginal, before));
  ASSERT_FALSE(before.IsEmpty());

  ASSERT_TRUE(LoadCopy(CAMWEB_CFG::GetInstance(false), UNITTESTS_CAMWEB_CFG_REPOSITORYINI));

  ASSERT_TRUE(ReadFile(xpathoriginal, after));
  EXPECT_TRUE(before.Compare(after));

  XDIR* xdir = GEN_XFACTORY.Create_Dir();
  ASSERT_TRUE(xdir != NULL);
  EXPECT_FALSE(xdir->Exist(xpathdirtmp));
  GEN_XFACTORY.Delete_Dir(xdir);
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST_F(CAMWEBCFGFIXTURE, RepositoryIniIsSafe)
* @brief      The repository assets/camweb.ini follows the CLAUDE.md security rules: it listens only on 127.0.0.1,
*             without authentication, and has no login or passwords (real values go in camweb.local.ini, which is
*             not in the repository).
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST_F(CAMWEBCFGFIXTURE, RepositoryIniIsSafe)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  ASSERT_TRUE(LoadCopy(cfg, UNITTESTS_CAMWEB_CFG_REPOSITORYINI));

  EXPECT_EQ(0, cfg.WebServer_GetLocalAddress()->Compare(NL("127.0.0.1")));
  EXPECT_FALSE(cfg.WebServer_IsAuthenticatedAccess());
  EXPECT_TRUE(cfg.WebServer_GetLogin()->IsEmpty());
  EXPECT_TRUE(cfg.WebServer_GetPassword()->IsEmpty());
  #ifdef DIO_STREAMTLS_ACTIVE
  EXPECT_TRUE(cfg.WebServer_GetPrivateKeyPassword()->IsEmpty());
  #endif
}


}
#endif
